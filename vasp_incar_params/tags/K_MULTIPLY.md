# K MULTIPLY

> 来源：[VASP Wiki · K MULTIPLY](https://vasp.at/wiki/K_MULTIPLY)

**说明**：sets the per-direction k-point grid multiplier for downsampling from a denser

| 字段 | 值 |
| --- | --- |
| 标签 | `K MULTIPLY` |
| 类型 | [integer array] |
| 默认值 | -1 -1 -1 if not set in INCAR |

## INCAR 用法示例

```text
K_MULTIPLY = 2
```

```text
K_MULTIPLY = 12 12 1
```

## 官方文档

K_MULTIPLY sets the per-direction k-point grid multiplier for downsampling from a denser [WAVECAR](https://vasp.at/wiki/WAVECAR)

---

K_MULTIPLY specifies the ratio between the denser k-point grid stored in the [WAVECAR](https://vasp.at/wiki/WAVECAR) (or [vaspwave.h5](https://vasp.at/wiki/Vaspwave.h5)) and the coarser grid of the current calculation, for each of the three reciprocal-lattice directions independently.

When K_MULTIPLY is set, [LDOWNSAMPLE](https://vasp.at/wiki/LDOWNSAMPLE) is automatically set to `LDOWNSAMPLE = .TRUE.`.

By default, [LDOWNSAMPLE](https://vasp.at/wiki/LDOWNSAMPLE) triggers an automatic search that tries the *same* multiplier in all three directions. This works for isotropic grids but fails for anisotropic ones, e.g., when the [WAVECAR](https://vasp.at/wiki/WAVECAR) contains a 24×24×1 grid and the current calculation uses a 2×2×1 grid (requiring multipliers 12, 12, 1). In such cases, K_MULTIPLY must be set explicitly.

> **Tip**: For isotropic grids the automatic search is fast and K_MULTIPLY is not required. Use K_MULTIPLY when the grid ratio differs between directions.

> **Mind**: Available as of VASP 6.6.1

- [1 Usage](https://vasp.at/wiki/#Usage)

- [1.1 Single value](https://vasp.at/wiki/#Single_value)

- [1.2 Three values (anisotropic)](https://vasp.at/wiki/#Three_values_(anisotropic))

- [2 Related tags and articles](https://vasp.at/wiki/#Related_tags_and_articles)

- [3 References](https://vasp.at/wiki/#References)

### Usage

#### Single value

```
```

The value is replicated to all three directions, equivalent to `K_MULTIPLY = 2 2 2`.

#### Three values (anisotropic)

```
K_MULTIPLY = 12 12 1
```

Each value specifies the multiplier for the first, second, and third reciprocal-lattice direction, respectively. This is required when the dense-to-coarse grid ratio is not the same in every direction.

> **Warning**: All values must be positive integers. Providing any number of values other than 1 or 3 will cause an error.

### Related tags and articles

[LDOWNSAMPLE](https://vasp.at/wiki/LDOWNSAMPLE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22K_MULTIPLY%22_incategory:%22Examples%22)

### References

---

分类：Constrained-random-phase approximation、INCAR tag、Many-body perturbation theory、Wannier functions
