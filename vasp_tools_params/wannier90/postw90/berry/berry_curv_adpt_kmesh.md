# berry_curv_adpt_kmesh

> 来源：[wannier90 · berry](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#integer-berry_curv_adpt_kmesh)

| 字段 | 值 |
| --- | --- |
| 参数 | `berry_curv_adpt_kmesh` |
| 类型 | integer |
| 默认值 | 1 |

## 官方文档

If a positive integer $n$ is given and `berry_task=ahc`[or
`berry_task=shc`], an $n\times n\times n$ mesh is placed around points
on the uniform mesh (defined by either `berry_kmesh` or
`berry_kmesh_spacing`) where the magnitude of the $k$-space Berry
curvature[$k$-space Berry curvature-like term of SHC] exceeds the
threshold value specified in `berry_curv_adpt_kmesh_thresh`. This can
be used to densify the BZ integration mesh around spikes in the Berry
curvature[Berry curvature-like term of SHC].

The default value is 1.
