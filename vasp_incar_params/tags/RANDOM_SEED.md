# RANDOM SEED

> 来源：[VASP Wiki · RANDOM SEED](https://vasp.at/wiki/RANDOM_SEED)

**说明**：specifies the seed of the random-number generator (compile VASP with -Dtbdyn).

| 字段 | 值 |
| --- | --- |
| 标签 | `RANDOM SEED` |
| 类型 | [integer][integer][integer] |
| 默认值 | based on the system clock |

## 官方文档

RANDOM_SEED specifies the seed of the random-number generator (compile VASP with [-Dtbdyn](https://vasp.at/wiki/Precompiler_options#-Dtbdyn)).

---

The random-number generator (RNG) generates a sequence of random numbers, which is initialized by the tag RANDOM_SEED.
For example, in molecular dynamics simulations, the RNG can be used to initialize atomic velocities. Hence, the seed for the RNG influences the trajectory of a molecular dynamics simulation.
The three integers of RANDOM_SEED must fulfill these conditions:

```
0 <= RANDOM_SEED(1) < 900000000
0 <= RANDOM_SEED(2) < 1000000
0 <= RANDOM_SEED(3)
```

A typical input for the RANDOM_SEED looks like this:

```
```

The initial value of RANDOM_SEED and the value after each MD step are written to the [REPORT](https://vasp.at/wiki/REPORT) file.

> **Tip**: If multiple molecular dynamics runs with different random seeds result in inconsistent time averages, then not enough configurations were sampled. Hence, longer or more trajectories are required to get converged ensemble averages.

> **Mind**: If no RANDOM_SEED is set in the INCAR then the used value will depend on the system time. For example, in molecular dynamics simulations, initial velocities will be different each time VASP is executed (if TEBEG is used and no velocities are provided in the POSCAR file). Hence, the trajectories will diverge. If reproducibility is desired the RANDOM_SEED has to be set manually.

### Related tags and articles

[RANDOM_GENERATOR](https://vasp.at/wiki/RANDOM_GENERATOR), [IBRION](https://vasp.at/wiki/IBRION), [MDALGO](https://vasp.at/wiki/MDALGO)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22RANDOM_SEED%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Molecular dynamics
