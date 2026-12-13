# 轨迹编辑器 · Route Track Editor

一个浏览器里就能用的**自定义轨迹规划工具**：在地图上点选路径 → 自动生成平滑轨迹（或吸附真实路网）→ 导出 WGS-84 坐标 JSON。
附带一个把轨迹按真实跑步速度注入安卓模拟器的 Python 参考脚本。

单文件前端，无需构建、无需安装，双击 `index.html` 即可使用。

## 功能

- **自由点选**：地图上任意位置点路径点，广场、操场、园区内部都可以，不限于道路；
- **三种底图**：标准地图 / 卫星图 / 卫星+标注，左上角图层控件切换（卫星图更适合辨认操场跑道、广场边界）；
- **平滑曲线**：Chaikin 平滑 + 等距重采样，轨迹自然，绿点可拖动微调；
- **吸附道路（可选）**：调用 OSRM 公共步行路网服务，把路径吸附到真实道路上；
- **坐标换算**：内置 WGS-84 ↔ GCJ-02 互转。地图使用高德瓦片（GCJ-02 坐标系），导出统一为 WGS-84（与 GPS 上报/模拟器注入一致）；
- **导出**：一键复制 JSON 或下载 `.json` 文件；
- **缩放修复**：瓦片原生最高 18 级，更高缩放级别用拉伸显示，不会白屏。

## 文件说明

| 文件 | 说明 |
|---|---|
| `index.html` | 轨迹编辑器本体（Leaflet + 高德瓦片，单文件） |
| `inject_route.py` | 参考实现：读取轨迹 JSON，按设定速度注入模拟器位置 |
| `sample_route.json` | 示例轨迹：半径约 120m 的圆形路线（37 点，WGS-84） |

## 快速开始

1. 双击 `index.html`（或拖入浏览器）；
2. 地图缩放到目标区域，依次点击路径点；
3. 点 **生成平滑轨迹**（或 **吸附道路**），红色/蓝色线即预览轨迹；
4. 点 **复制轨迹 JSON** 或 **下载 .json**。

> 需要联网：地图瓦片来自高德，`index.html` 的 Leaflet 来自 jsDelivr CDN，"吸附道路"调用 OSRM 公共服务（有速率限制，批量使用请自建）。

### 导出格式

```json
[[113.351463, 23.167233], [113.351583, 23.167247], ...]
```

数组元素为 `[经度, 纬度]`（WGS-84），按行进顺序排列。

## 注入参考脚本 inject_route.py

按"每 10 米一个点、速度 3.2 m/s（约 5'13"/公里）"把轨迹灌进模拟器。支持两种通道：

```bash
# MuMu 模拟器（MuMuManager 官方定位接口）
python inject_route.py sample_route.json --mumu "D:/MuMuPlayer6/MuMuPlayer/nx_main/MuMuManager.exe" --vm 0

# Android Studio 模拟器等支持 emu 控制台的设备
python inject_route.py sample_route.json --adb adb --serial emulator-5554

# 只打印采样结果（不注入，检查轨迹是否合理）
python inject_route.py sample_route.json --dry-run
```

参数：`--speed` 速度（米/秒，默认 3.2）、`--step` 采样间隔（米，默认 10）。
只依赖 Python 3 标准库，`--dry-run` 无任何外部依赖。

## 兼容性备注

- 编辑器在 Chrome / Edge 现代浏览器测试通过；
- 高德瓦片对缩放级别 18 以上的请求会返回空白，已用 `maxNativeZoom` 拉伸规避；
- OSRM 公共服务（router.project-osrm.org）在中国大陆访问不稳定，失败时请改用"生成平滑轨迹"或自建 OSRM。
- 部分模拟器（如 MuMu 6）的 ADB 端口会漂移（16384/16385 之间），以 `MuMuManager.exe info` 输出为准。

## 声明

本工程仅用于自有应用开发与测试（运动类 App 的轨迹/定位功能验证）。请勿用于任何违反目标平台条款或法律法规的用途。
