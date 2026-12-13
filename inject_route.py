#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
inject_route.py — 按真实跑步速度把一条轨迹注入模拟器（参考实现）

输入：轨迹 JSON，格式为 [[lon, lat], [lon, lat], ...]（WGS-84，编辑器直接导出）
输出：无（向模拟器持续注入位置）

支持两种下发方式：
  1. MuMu 模拟器（默认）：调用 MuMuManager.exe control -v <idx> tool location
  2. 任意 AVD / 支持 emu 控制台的模拟器：adb emu geo fix <lon> <lat>

用法示例：
  python inject_route.py route.json --mumu "D:/MuMuPlayer6/MuMuPlayer/nx_main/MuMuManager.exe" --vm 0
  python inject_route.py route.json --adb adb --serial emulator-5554
  python inject_route.py route.json --dry-run          # 只打印采样结果，不注入

参数说明：
  --speed   米/秒，默认 3.2（约 5'13"/公里）；2.78≈6'00"，3.33≈5'00"
  --step    采样间隔（米），默认 10
"""
import argparse
import json
import os
import subprocess
import sys
import time


def load_points(path):
    """读取 [[lon, lat], ...] 或 [{"lon":..,"lat":..}, ...] 格式"""
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    pts = []
    for item in data:
        if isinstance(item, dict):
            pts.append((float(item.get('lon')), float(item.get('lat'))))
        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            pts.append((float(item[0]), float(item[1])))
    return pts


def seg_dist_m(a, b):
    """两点间近似距离（米）"""
    dlat = (b[1] - a[1]) * 111000.0
    dlon = (b[0] - a[0]) * 111000.0 * 0.92
    return (dlat * dlat + dlon * dlon) ** 0.5


def resample(points, step_m):
    """按 step_m 均匀重采样"""
    out = [points[0]]
    for i in range(1, len(points)):
        a, b = points[i - 1], points[i]
        d = seg_dist_m(a, b)
        n = max(1, int(round(d / step_m)))
        for k in range(1, n + 1):
            t = k / n
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def main():
    ap = argparse.ArgumentParser(description='轨迹注入参考实现')
    ap.add_argument('route', help='轨迹 JSON 文件路径')
    ap.add_argument('--speed', type=float, default=3.2, help='速度 m/s，默认 3.2')
    ap.add_argument('--step', type=float, default=10.0, help='采样间隔 m，默认 10')
    ap.add_argument('--mumu', default=None,
                    help='MuMuManager.exe 路径（MuMu 方式；不传则自动尝试常见路径）')
    ap.add_argument('--vm', default='0', help='MuMu 实例序号，默认 0')
    ap.add_argument('--adb', default=None, help='adb 路径（emu geo fix 方式）')
    ap.add_argument('--serial', default=None, help='adb 设备序列号（配合 --adb）')
    ap.add_argument('--dry-run', action='store_true', help='只打印，不注入')
    args = ap.parse_args()

    pts = load_points(args.route)
    if len(pts) < 2:
        print('轨迹文件至少需要 2 个点')
        sys.exit(1)

    total_m = sum(seg_dist_m(pts[i - 1], pts[i]) for i in range(1, len(pts)))
    sampled = resample(pts, args.step)
    interval = args.step / args.speed
    print(f'轨迹点={len(pts)}  总长={total_m:.0f}m  '
          f'采样点={len(sampled)}  间隔={interval:.2f}s（约 {1000/args.speed/60:.1f} 分/公里）')

    if args.dry_run:
        for i, (lon, lat) in enumerate(sampled[:5], 1):
            print(f'  [{i}] {lat:.6f}, {lon:.6f}')
        print(f'  ... 共 {len(sampled)} 个点')
        return

    t0 = time.time()
    for i, (lon, lat) in enumerate(sampled, 1):
        if args.adb:
            cmd = [args.adb]
            if args.serial:
                cmd += ['-s', args.serial]
            cmd += ['emu', 'geo', 'fix', f'{lon:.6f}', f'{lat:.6f}']
        else:
            mgr = args.mumu
            if not mgr:
                for cand in (
                    r'D:\MuMuPlayer6\MuMuPlayer\nx_main\MuMuManager.exe',
                    r'C:\Program Files\Netease\MuMu\nx_main\MuMuManager.exe',
                    r'D:\MuMuPlayer\MuMuPlayer\nx_main\MuMuManager.exe',
                ):
                    if os.path.exists(cand):
                        mgr = cand
                        break
            if not mgr or not os.path.exists(mgr):
                print('未找到 MuMuManager.exe，请用 --mumu 指定，或改用 --adb')
                sys.exit(1)
            cmd = [mgr, 'control', '-v', args.vm, 'tool', 'location',
                   '--longitude', f'{lon:.6f}', '--latitude', f'{lat:.6f}']
        subprocess.run(cmd, capture_output=True, timeout=30)
        if i % 10 == 0:
            print(f'  注入进度 {i}/{len(sampled)}')
        time.sleep(interval)
    print(f'完成：{len(sampled)} 个点，用时 {time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()
