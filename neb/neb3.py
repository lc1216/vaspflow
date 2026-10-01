# -*- coding: utf-8 -*-
import os
import re
import shutil
from pathlib import Path
from core import parse_poscar, setup_magmom_and_u, smart_modify_incar, TM_DATA


def run_neb3_workflow(args=None):
    cwd = Path.cwd()
    print("\n======================================================================================")
    print(" 🧭 VASPFLOW NEB 工作流 (三): 过渡态收敛资产链式续算空间组装面板")
    print("======================================================================================")
    
    img_dirs = [d for d in cwd.iterdir() if d.is_dir() and re.match(r'^\d\d$', d.name)]
    img_dirs.sort(key=lambda x: x.name)
    
    if len(img_dirs) < 2:
        print("[-] 错误: 在当前执行目录下未检测到合规的 NEB 镜像文件夹序列 (00, 01...)")
        return
        
    first_folder = img_dirs[0].name
    end_folder = img_dirs[-1].name
    restart_base = cwd.parent / "path_restart" if cwd.name == "path" else cwd / "path_restart"
        
    print(f"[*] 智能判定成功！全新的过渡态续算环境将部署至: ./{restart_base.name}/")
    restart_base.mkdir(exist_ok=True)
    
    print(f"[*] 正在跨目录拉平原子资产拓扑结构...")
    for d_path in img_dirs:
        d = d_path.name
        target_img_dir = restart_base / d
        target_img_dir.mkdir(parents=True, exist_ok=True)
        
        if d == first_folder or d == end_folder:
            shutil.copy2(d_path / "POSCAR", target_img_dir / "POSCAR")
            print(f"  [+] 边界端点 {d} : 继承固定格点 POSCAR 成功")
        else:
            src_contcar = d_path / "CONTCAR"
            if src_contcar.exists() and src_contcar.stat().st_size > 0:
                shutil.copy2(src_contcar, target_img_dir / "POSCAR")
                print(f"  [√] 演化镜像 {d} : 成功将最新 CONTCAR 转变为新 POSCAR")
            else:
                shutil.copy2(d_path / "POSCAR", target_img_dir / "POSCAR")
                print(f"  [-] 演化镜像 {d} : 未检测到有效 CONTCAR，降级沿用旧 POSCAR")
                
        for f in ["POTCAR", "KPOINTS"]:
            if (cwd / f).exists():
                shutil.copy2(cwd / f, target_img_dir / f)

    for f in ["KPOINTS", "POTCAR", "vasp_slurm.sh"]:
        if (cwd / f).exists():
            shutil.copy2(cwd / f, restart_base / f)
        
    shutil.copy2(restart_base / first_folder / "POSCAR", restart_base / "POSCAR")
    print(f"  [√] 主干环境 : 主启动参考文件 ./{restart_base.name}/POSCAR 部署成功")

    print("-" * 86)
    spin_choice = input("[?] 是否开启自旋极化计算以进行更精准的续算？ (y/n, 默认 y): ").strip().lower() or 'y'
    
    if (cwd / "INCAR").exists() and (cwd / "INCAR").stat().st_size > 0:
        shutil.copy2(cwd / "INCAR", restart_base / "INCAR")
    else:
        print("  [-] 提示: 未找到母版 INCAR，已创建空白 INCAR。")
        (restart_base / "INCAR").touch()
    p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(restart_base / first_folder / "POSCAR")
    
    if spin_choice == 'y':
        print(f"  [*] 正在为续算 INCAR 重组自旋及 Hubbard U 资产矩阵...")
        if p_only_metals:
            overrides = {'ISPIN': 1}
            to_disable = ['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ']
        else:
            shared_u_dict = {el: data['u_default'] for el, data in TM_DATA.items()}
            try:
                parent_ldauu = None
                with open(cwd / "INCAR", 'r', encoding='utf-8', errors='ignore') as inf:
                    ilines = inf.readlines()
                for iline in ilines:
                    iline_clean = iline.split('#')[0].split('!')[0].strip()
                    if '=' in iline_clean:
                        k, v = map(str.strip, iline_clean.split('=', 1))
                        if k.upper() == 'LDAUU':
                            parent_ldauu = v.split()
                            break
                if parent_ldauu and len(parent_ldauu) == len(p_elements):
                    for el, u_val_str in zip(p_elements, parent_ldauu):
                        try:
                            shared_u_dict[el] = float(u_val_str)
                        except ValueError:
                            pass
            except Exception:
                pass
            
            mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name="NEB-Restart", u_dict=shared_u_dict)
            overrides = {'ISPIN': 2}
            # 无过渡金属时 helper 返回空串，绝不能写出无值的 MAGMOM 行
            if mag_str:
                overrides['MAGMOM'] = mag_str
            to_disable = []
            if p_has_tm:
                overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})
                
        smart_modify_incar(restart_base / "INCAR", overrides, to_disable=to_disable)
        print(f"  [√] 自旋完全体 INCAR 调整完毕 (ISPIN=2, MAGMOM 磁矩已刷新)")
    else:
        print(f"  [*] 正在彻底从续算 INCAR 中剥离自旋与所有 Hubbard U 资产...")
        overrides = {'ISPIN': 1}
        to_disable = ['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ']
        smart_modify_incar(restart_base / "INCAR", overrides, to_disable=to_disable)
        print(f"  [√] 闭合自旋 INCAR 调整完毕 (ISPIN=1, 磁矩与 LDAU 标签已彻底移除)")
        
    print("=" * 86)
    print(f"[√] 🎉 过渡态续算环境搭建完毕！请执行提交：")
    print(f"    👉 cd {restart_base.resolve()} && sbatch vasp_slurm.sh")
    print("======================================================================================")