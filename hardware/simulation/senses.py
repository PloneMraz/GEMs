# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
What GEMs-v0 can know of itself: the readings of its sensors,
with their errors, and the estimate of its state made from them alone.

Senses  turns the simulated world into readings, every millisecond.
Estimator  turns readings into where the body is and how it moves: a Kalman
filter that carries the chest's motion on the inertial unit and corrects it by
the feet that stand, after Bloesch et al. (RSS 2012), "State Estimation for Legged
Robots - Consistent Fusion of Leg Kinematics and IMU". It has no other view of
the world: where the body is on the floor, and which way it faces, drift.

The inertial unit and the feet's force sensors were chosen on 2026-12-24, after
these figures were set (plan D-12: Xsens MTi-630, SRI M3564F). The figures are
published ones of comparable parts where there is one, marked assumed where there
is not, and none is better than what the chosen parts' makers state.
"""
import math

import mujoco
import numpy as np

G = np.array([0.0, 0.0, -9.81])
DT = 0.001                              # proprioception at 1 kHz: spec 05.3

# Joint encoders. ENCOS manual V3.13: one at the motor, an absolute one at the
# output; servo position error under 0.1 deg, "limited by encoder accuracy".
ENC_OFFSET = math.radians(0.1)          # a fixed error of each joint, anywhere within +/- this
ENC_NOISE = math.radians(0.01)          # assumed
RATE_NOISE = 0.02                       # rad/s at the output, assumed
# Inertial unit. Noise: Bosch's BMI088 flyer (BST-BMI088-FL000), the worse of
# Bosch's own two figures for the accelerometer; Xsens' MTi-630 has 0.007 and 60.
GYRO_DENSITY = math.radians(0.014)      # rad/s per root Hz
ACC_DENSITY = 230e-6 * 9.81             # m/s2 per root Hz
GYRO_OFFSET = math.radians(1.0)         # BMI088, zero offset; averaged out at start-up
ACC_OFFSET = math.radians(0.2) * 9.81   # what tilts level by 0.2 deg, the static accuracy of the MTi-630
BAND = 500.0                            # Hz, half the sampling rate
START_UP = 1.0                          # s held still before the run, to average the gyro
# Force under each sole: assumed. SRI's M3564F states 1% nonlinearity and
# hysteresis, 3% crosstalk; its board resolves 1/5000 of the range, 1 N.
SOLE_SCALE, SOLE_NOISE = 0.05, 5.0      # of the reading; N
CONTACT_ON, CONTACT_OFF = 80.0, 40.0    # N, when a sole counts as standing


def skew(v):
    return np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])


def cross(a, b):
    return np.array([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]])


def exp3(v):
    a = math.sqrt(v @ v)
    K = skew(v)
    if a < 1e-9:
        return np.eye(3) + K
    return np.eye(3) + math.sin(a) / a * K + (1 - math.cos(a)) / (a * a) * K @ K


class Senses:
    """The readings. Offsets are drawn once from the seed, noise at every reading."""

    def __init__(self, m, names, seed):
        self.rng = r = np.random.default_rng(seed)
        self.q = np.array([m.joint(n).qposadr[0] for n in names])
        self.v = np.array([m.joint(n).dofadr[0] for n in names])
        self.enc = r.uniform(-ENC_OFFSET, ENC_OFFSET, len(names))
        self.gyro = r.uniform(-GYRO_OFFSET, GYRO_OFFSET, 3)
        self.acc = r.uniform(-ACC_OFFSET, ACC_OFFSET, 3)
        self.sole = 1 + r.uniform(-SOLE_SCALE, SOLE_SCALE, 2)
        self.adr = {n: m.sensor(n).adr[0] for n in ("gyro", "accel", "l_sole_force", "r_sole_force")}

    def read(self, d, q, v):
        """`q`, `v`: the world when `d`'s inertial and force readings were taken."""
        r, s, a = self.rng, d.sensordata, self.adr
        n = len(self.q)
        return dict(
            q=q[self.q] + self.enc + r.normal(0, ENC_NOISE, n),
            dq=v[self.v] + r.normal(0, RATE_NOISE, n),
            gyro=s[a["gyro"]:a["gyro"] + 3] + self.gyro + r.normal(0, GYRO_DENSITY * math.sqrt(BAND), 3),
            acc=s[a["accel"]:a["accel"] + 3] + self.acc + r.normal(0, ACC_DENSITY * math.sqrt(BAND), 3),
            sole=np.maximum(0, np.array([s[a["l_sole_force"]], s[a["r_sole_force"]]]) * self.sole + r.normal(0, SOLE_NOISE, 2)))

    def start_up(self, R):
        """Averages of the gyro and the accelerometer over START_UP, the body held still at attitude R."""
        k = 1 / math.sqrt(START_UP)
        return (self.gyro + self.rng.normal(0, GYRO_DENSITY * k, 3),
                -R.T @ G + self.acc + self.rng.normal(0, ACC_DENSITY * k, 3))


class Estimator:
    """State: attitude, velocity and position of the inertial unit, the offsets
    of its gyro and accelerometer, and where the two feet stand. Errors are kept
    in that order, three each, attitude's in the unit's own frame."""
    FEET = ("l_foot", "r_foot")

    def __init__(self, m, S, first, pelvis, start):
        """`first`: the joints' first angles; `pelvis`: where the body takes its
        pelvis to be; `start`: Senses.start_up's averages."""
        self.m, self.S = m, S
        self.k = mujoco.MjData(m)               # the body's own skeleton, pelvis at the origin
        self.site = m.site("imu").id
        self.torso = m.body("torso").id
        self.fid = [m.body(n).id for n in self.FEET]
        gyro, acc = start
        self.bg, self.ba = gyro.copy(), np.zeros(3)
        s, Rs, _, _, feet, _ = self.kin(first, np.zeros(len(first)))
        # level from the accelerometer; which way it faces is taken as given
        up = acc / np.linalg.norm(acc)
        x = Rs[0] - up * (Rs[0] @ up)           # the world's x in the unit's frame, made square to up
        x /= np.linalg.norm(x)
        self.R = np.array([x, cross(up, x), up])
        Rp = self.R @ Rs.T
        self.p = pelvis + Rp @ s
        self.v = np.zeros(3)
        self.f = [pelvis + Rp @ x for x in feet]
        self.P = np.diag(np.repeat([(math.radians(0.2))**2, 1e-4, 1e-6, (GYRO_DENSITY)**2, (ACC_OFFSET / 2)**2, 1e-6, 1e-6], 3))
        self.on = [True, True]

    def kin(self, q, dq):
        """The unit and the feet as the encoders place them, in the pelvis frame."""
        m, k = self.m, self.k
        k.qpos[:7] = 0, 0, 0, 1, 0, 0, 0
        k.qpos[7:] = self.S[6:, 6:] @ q
        mujoco.mj_kinematics(m, k)
        mujoco.mj_comPos(m, k)
        qd = self.S[:, 6:] @ dq
        jp, jr = np.zeros((3, m.nv)), np.zeros((3, m.nv))
        mujoco.mj_jacSite(m, k, jp, jr, self.site)
        s, Rs = k.site_xpos[self.site].copy(), k.site_xmat[self.site].reshape(3, 3).copy()
        ds, ws = jp @ qd, jr @ qd
        feet, dfeet = [], []
        for b in self.fid:
            mujoco.mj_jacBody(m, k, jp, None, b)
            feet.append(k.xpos[b].copy())
            dfeet.append(jp @ qd)
        return s, Rs, ds, ws, feet, dfeet

    def step(self, z):
        """One millisecond of readings."""
        s, Rs, ds, ws, feet, dfeet = self.kin(z["q"], z["dq"])
        w, a = z["gyro"] - self.bg, z["acc"] - self.ba
        R = self.R
        F = np.eye(21)
        F[0:3, 0:3] -= skew(w) * DT
        F[0:3, 9:12] = -DT * np.eye(3)
        F[3:6, 0:3] = -R @ skew(a) * DT
        F[3:6, 12:15] = -R * DT
        F[6:9, 3:6] = DT * np.eye(3)
        self.p = self.p + self.v * DT
        self.v = self.v + (R @ a + G) * DT
        self.R = R = R @ exp3(w * DT)
        P = F @ self.P @ F.T
        P[np.diag_indices(21)] += np.repeat([(3 * GYRO_DENSITY)**2 * DT, 0.05**2 * DT, 0, (1e-5)**2 * DT, (1e-4)**2 * DT, 0.01**2 * DT, 0.01**2 * DT], 3)
        # each foot in the unit's frame, and how fast it moves there
        H, res, var = [], [], []
        for i in (0, 1):
            h = Rs.T @ (feet[i] - s)
            dh = Rs.T @ (dfeet[i] - ds - cross(ws, feet[i] - s))
            c = 15 + 3 * i
            stands = z["sole"][i] > (CONTACT_OFF if self.on[i] else CONTACT_ON)
            if stands and not self.on[i]:       # a new foothold: where the encoders put it
                A = np.zeros((3, 21))
                A[:, 0:3], A[:, 6:9] = -R @ skew(h), np.eye(3)
                self.f[i] = self.p + R @ h
                T = np.eye(21)
                T[c:c + 3] = A
                P = T @ P @ T.T
                P[range(c, c + 3), range(c, c + 3)] += 0.003**2
            self.on[i] = stands
            if not stands:
                self.f[i] = self.p + R @ h
                continue
            e = R.T @ (self.f[i] - self.p)
            J = np.zeros((6, 21))
            J[:3, 0:3], J[:3, 6:9], J[:3, c:c + 3] = skew(e), -R.T, R.T
            # the sole stands still: v + R (w x h + dh) = 0, written in the unit's frame
            vb = R.T @ self.v
            J[3:, 0:3], J[3:, 3:6], J[3:, 9:12] = skew(vb), R.T, skew(h)
            H.append(J)
            res += [h - e, -(vb + cross(w, h) + dh)]
            var += [0.004**2] * 3 + [0.06**2] * 3
        if H:
            H = np.vstack(H)
            X = P @ H.T
            K = np.linalg.solve(H @ X + np.diag(var), X.T).T
            x = K @ np.concatenate(res)
            P = P - K @ X.T
            self.R = self.R @ exp3(x[0:3])
            self.v, self.p = self.v + x[3:6], self.p + x[6:9]
            self.bg, self.ba = self.bg + x[9:12], self.ba + x[12:15]
            self.f = [self.f[0] + x[15:18], self.f[1] + x[18:21]]
        self.P = (P + P.T) / 2
        self.now = (z["q"], z["dq"], s, Rs, ds, ws, z["gyro"] - self.bg)

    def write(self, d):
        """Put the estimate into `d`, the body's own picture of itself."""
        q, dq, s, Rs, ds, ws, w = self.now
        Rp = self.R @ Rs.T
        wp = self.R @ w - Rp @ ws               # the pelvis turns as the chest does, less the trunk
        quat = np.zeros(4)
        mujoco.mju_mat2Quat(quat, Rp.ravel())
        d.qpos[:3] = self.p - Rp @ s
        d.qpos[3:7] = quat
        d.qpos[7:] = self.S[6:, 6:] @ q
        d.qvel[:3] = self.v - cross(wp, Rp @ s) - Rp @ ds
        d.qvel[3:6] = Rp.T @ wp
        d.qvel[6:] = self.S[6:, 6:] @ dq
