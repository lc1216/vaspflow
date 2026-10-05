# smr_type

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#characterlen120-smr_type)

| 字段 | 值 |
| --- | --- |
| 参数 | `smr_type` |
| 类型 | character(len=120) |
| 默认值 | gauss |

## 官方文档

Defines the analytical form used for the broadened delta function in the
computation of the DOS and similar quantities defined on the energy
axis.

- `gauss`: Gaussian smearing

- `m-pN`: derivative of the $N$-th order Methfessel-Paxton function
    ($N\geq 0$). Example: `m-p2` for the second-order Methfessel-Paxton
    function. If only `m-p` is provided, the first-order function is
    used, i.e., it is equivalent to `m-p1`.

- `m-v` or `cold`: derivative of the Marzari--Vanderbilt cold-smearing
    function

- `f-d`: derivative of the Fermi-Dirac distribution function

The default value is `gauss`.
