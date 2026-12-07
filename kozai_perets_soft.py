import rebound
import reboundx
import numpy as np
import astropy 
import pandas as pd
import tqdm

cgs_Msun = astropy.constants.M_sun.cgs.value
cgs_au = astropy.constants.au.cgs.value
cgs_G = astropy.constants.G.cgs.value
cgs_year = (1*astropy.units.year).cgs.value


deg_to_rad = np.pi / 180.
sim_time_year = cgs_year / (cgs_au**3. / cgs_G / cgs_Msun)**.5

sim = rebound.Simulation()
sim.add(m=1.2)
sim.add(m=0.1, a=1, e=0.01, omega=np.pi/2, inc=87. * deg_to_rad)
sim.add(m=0.1, a=30, e=0.7, omega=np.pi/2)

rebx = reboundx.Extras(sim)
softened_force = rebx.load_force("softened_force")
rebx.add_force(softened_force)
sim.particles[0].params["softening_length"] = 0.9
sim.particles[1].params["softening_length"] = 0.9
sim.particles[2].params["softening_length"] = 0.9

cols = ["a1", "e1", "i1", "o1", "O1", "a2", "e2", "i2", "o2", "O2"]
# orbit_data = pd.DataFrame(columns=cols)
orbit_data = []
for ii in tqdm.tqdm(range(1_000)):
    sim.integrate(sim.t + 1e3 * sim_time_year)
    orbs = sim.orbits()
    row = dict.fromkeys(cols, pd.NA)  # blank values for every column

    row["a1"] = orbs[0].a
    row["e1"] = orbs[0].e
    row["i1"] = orbs[0].inc
    row["o1"] = orbs[0].omega
    row["O1"] = orbs[0].Omega

    row["a2"] = orbs[1].a
    row["e2"] = orbs[1].e
    row["i2"] = orbs[1].inc
    row["o2"] = orbs[1].omega
    row["O2"] = orbs[1].Omega

    orbit_data.append(row)

orbit_data = pd.DataFrame(orbit_data, columns=cols)
orbit_data.to_parquet("kozai_data_soft.pq")


 