# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""The left Linker Hand O6 as triangles, for render_form.py: the collision hulls of
its maker's model (hardware/simulation/hand), fingers a little bent, hung from the
wrist roll axis, mm.

    python3 hardware/design/industrial/hand_mesh.py OUT.npz      # needs mujoco
"""
import pathlib
import sys

import mujoco
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "simulation"))
import hands  # noqa: E402

FACE = 0.032        # m from the wrist roll axis to the hand's face (kinematics §2)

spec = mujoco.MjSpec()
hands.attach(spec, None, "l", FACE)
m = spec.compile()
d = mujoco.MjData(m)
for i in range(m.njnt):
    lo, hi = m.jnt_range[i]
    n = m.joint(i).name
    d.qpos[m.jnt_qposadr[i]] = lo + (hi - lo) * (0.55 if "thumb" in n and "yaw" in n else 0.16)
mujoco.mj_forward(m, d)
out = {}
for g in range(m.ngeom):
    if m.geom_type[g] != mujoco.mjtGeom.mjGEOM_MESH:
        continue
    k = m.geom_dataid[g]
    v = m.mesh_vert[m.mesh_vertadr[k]:m.mesh_vertadr[k] + m.mesh_vertnum[k]]
    f = m.mesh_face[m.mesh_faceadr[k]:m.mesh_faceadr[k] + m.mesh_facenum[k]]
    out["%02d" % g] = 1000 * (v[f].reshape(-1, 3) @ d.geom_xmat[g].reshape(3, 3).T + d.geom_xpos[g]).reshape(-1, 3, 3)
np.savez(sys.argv[1], **out)
print("Wrote %s, %d hulls" % (sys.argv[1], len(out)))
