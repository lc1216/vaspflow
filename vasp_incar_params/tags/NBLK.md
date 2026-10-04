# NBLK

> 来源：[VASP Wiki · NBLK](https://vasp.at/wiki/NBLK)

**说明**：determines the blocking factor in many BLAS level 3 routines.

| 字段 | 值 |
| --- | --- |
| 标签 | `NBLK` |
| 类型 | [integer] |
| 默认值 | -1 VASP.4.6 = 256 in VASP.5.2, if dfast |
| 默认值条件 | VASP.4.6 → 256 |

## 官方文档

NBLK determines the blocking factor in many BLAS level 3 routines.

---

In some cases, VASP has to perform a unitary transformation of the current orbitals. This is done using a work array CBLOCK and the following FORTRAN code:

```
      DO 100 IBLOCK=0,NPL-1,NBLK
         ILEN=MIN(NBLK,NPL-IBLOCK)
         DO 200 N1=1,N
            DO 200 M=1,ILEN
            CBLOCK(M,N1)=C(M+IBLOCK,N1)
            C(M+IBLOCK,N1)=0
  200    CONTINUE
C        C(IBLOCK+I,N)=SUM_(J,K) CH(I,K) CBLOCK(K,N)
         CALL ZGEMM ('N', 'N', ILEN, N, N, (1.,0.), CBLOCK, NBLK, CH, N,
              &   (1.,0.), C(IBLOCK+1,1), NDIM)
  100 CONTINUE
```


[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NBLK%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Performance
