# IMAGES

> 来源：[VASP Wiki · IMAGES](https://vasp.at/wiki/IMAGES)

**说明**：Defines the number of VASP calculations in separate directories, (e.g., 01, 02, 03, etc.) for nudged elastic band calculations, parallel tempering, and thermodynamic integration.

| 字段 | 值 |
| --- | --- |
| 标签 | `IMAGES` |
| 类型 | [integer] |
| 默认值 | 0 |

## 官方文档

Defines the number of VASP calculations in separate directories, (e.g., 01, 02, 03, etc.) for [nudged elastic band](https://vasp.at/wiki/Nudged_elastic_bands) calculations, [parallel tempering](https://vasp.at/wiki/LTEMPER), and [thermodynamic integration](https://vasp.at/wiki/VCAIMAGES).

---

> **Mind**: Available as of VASP 6.2.0

IMAGES sets the number of independent VASP calculations in separate directories. The primary [INCAR](https://vasp.at/wiki/INCAR) file should be located in the root directory.
Other files such as [KPOINTS](https://vasp.at/wiki/KPOINTS), [POTCAR](https://vasp.at/wiki/POTCAR), and [POSCAR](https://vasp.at/wiki/POSCAR) can be placed in subdirectories, e.g., 01, 02, 03, etc., or in the root directory. Files in subdirectories take precedence over those in the root directory.

See [use cases](https://vasp.at/wiki/#Use_cases) described below.

### File handling

When VASP starts, it reads the file [INCAR](https://vasp.at/wiki/INCAR) in the root directory.
Subsequently, VASP splits the MPI communicator into subgroups for each image.
If an [INCAR](https://vasp.at/wiki/INCAR) file is present in the subdirectories 01, 02, 03, ..., VASP will process those afterward.
Otherwise, VASP continues reading from the root [INCAR](https://vasp.at/wiki/INCAR) file.
You can also provide image-specific data in the root [INCAR](https://vasp.at/wiki/INCAR)  file if the files are very similar

```
 # general INCAR tags
 TEBEG = 600

 # INCAR tags only on IMAGE 1
 IMAGE_1 {
   TEBEG = 400
 }

 # INCAR tags only on IMAGE 2
 IMAGE_2 {
   TEBEG = 500
 }
```

Here, images 3 and 4 would use [TEBEG](https://vasp.at/wiki/TEBEG)=600 because the value is not specified for the image.
The files [KPOINTS](https://vasp.at/wiki/KPOINTS) and [POTCAR](https://vasp.at/wiki/POTCAR) will be read from the subdirectory if available and from the root directory otherwise.
The [POSCAR](https://vasp.at/wiki/POSCAR) file and all other input files are always read from the subdirectories.
All [output files](https://vasp.at/wiki/Category:Output_files) (including [OUTCAR](https://vasp.at/wiki/OUTCAR) and [OSZICAR](https://vasp.at/wiki/OSZICAR)) are always written to the subdirectories.

To summarize, to run a calculation with IMAGES, you provide:

- an [INCAR](https://vasp.at/wiki/INCAR) file in the root directory

- optionally an overwriting [INCAR](https://vasp.at/wiki/INCAR) file in the subdirectories

- [POSCAR](https://vasp.at/wiki/POSCAR) files in the subdirectories

- [KPOINTS](https://vasp.at/wiki/KPOINTS) and [POTCAR](https://vasp.at/wiki/POTCAR) either in the root or in the subdirectories

### Use cases

Nudged elastic bands

If IMAGES is set without any other tag, an elastic-band calculation is performed. This defaults to the recommended nudged-elastic-band method, but other options are available by modifying the [SPRING](https://vasp.at/wiki/SPRING) tag. Please consider the [nudged-elastic-bands how-to](https://vasp.at/wiki/Nudged_elastic_bands) and the [SPRING](https://vasp.at/wiki/SPRING) tag for more information.

Thermodynamic coupling-constant integrations

When [VCAIMAGES](https://vasp.at/wiki/VCAIMAGES) is set in the [INCAR](https://vasp.at/wiki/INCAR) file, VASP computes a thermodynamic coupling-constant integration. This, in turn, sets IMAGES=2, running two VASP calculations in the subdirectories 01 and 02. Since this is a special case where the two calculations may have different computational costs, [NCORE_IN_IMAGE1](https://vasp.at/wiki/NCORE_IN_IMAGE1) can be set to force an unequal split of the processes across the two images. The tag [VCAIMAGES](https://vasp.at/wiki/VCAIMAGES) describes in more detail how to set up these calculations.

Parallel tempering/replica-exchange method and performing independent calculations

If the tag [LTEMPER](https://vasp.at/wiki/LTEMPER)=.TRUE. is set in the [INCAR](https://vasp.at/wiki/INCAR) file, VASP will perform parallel tempering calculations. In this case, it is necessary to provide different [POSCAR](https://vasp.at/wiki/POSCAR) files in each subdirectory and modify the [TEBEG](https://vasp.at/wiki/TEBEG) either by separate [INCAR](https://vasp.at/wiki/INCAR) files or nested IMAGE_*X*/[TEBEG](https://vasp.at/wiki/TEBEG) definitions in the root [INCAR](https://vasp.at/wiki/INCAR) file. For further details, refer to the description of the [LTEMPER](https://vasp.at/wiki/LTEMPER) tag. The combination [LTEMPER](https://vasp.at/wiki/LTEMPER)=.TRUE. and [NTEMPER](https://vasp.at/wiki/NTEMPER)=0, also allows to run entirely independent calculations in the individual subdirectories. This might be helpful to make better use of nodes with many cores.

### Related tags and articles

[VCAIMAGES](https://vasp.at/wiki/VCAIMAGES),
[LTEMPER](https://vasp.at/wiki/LTEMPER),
[nudged-elastic-bands how-to](https://vasp.at/wiki/Nudged_elastic_bands),
[SPRING](https://vasp.at/wiki/SPRING),
[IMAGE_1](https://vasp.at/wiki/IMAGE_1)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22IMAGES%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Parallelization、Transition states
