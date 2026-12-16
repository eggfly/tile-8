# TILE-8

**一格硅，装下一台游戏机。**

TILE-8 是一台做在硅片上的幻想游戏机。首代芯片代号 Solo，在 Tiny Tapeout IHP27a 上只占 1×1 tile。它能执行 CHIP-8、SUPER-CHIP 和 XO-CHIP 游戏指令，通过一颗 23LC1024 访问内存，输出四色 VGA 和单比特音频。冷启动需要先装载程序。设计处于仿真阶段，尚未上板。

[查看 3D 版图](https://eggfly.github.io/tile-8/) · [引脚和启动顺序](docs/info.md) · [仿真方法](test/README.md) · [可读 RTL](src/project.v) · [微程序](firmware.py)

## 构建

- 功能测试编译 `src/project.v`。官方 GDS 流程通过 `info.yaml` 读取由同一 RTL 生成的 `src/tile8_sg13cmos5l.v`。后者使用 IHP SG13CMOS5L 标准单元和时钟门控，专用于 ASIC 布局布线。请勿同时编译这两个同名顶层。
- 复现映射时指定含 `ihp-sg13cmos5l` 的 `PDK_ROOT`。参考版本为 Yosys 0.53（53c22ab7c）和 IHP-Open-PDK 04d45a1。脚本默认调用 yowasp-yosys，可用环境变量 `YOSYS` 指定路径。运行 `tools/map.sh --check` 逐字节验证网表。修改 RTL 后用 `tools/map.sh` 重新生成并一并提交。
- 运行 `python3 firmware.py` 生成 128 KiB 的空白启动镜像，再用 `python3 loader/image.py game.ch8 game.bin --font font.bin --ticks 15` 装入自有程序。字体文件由 80 字节小字体和 160 字节大字体组成。游戏从 0x200 开始，双平面从 0x10000 开始，微程序位于 0x1E000。
- `loader/preload.py` 使用 MicroPython 风格的 SPI 接口，需按实际硬件配置引脚和总线释放函数。运行 `python3 loader/test.py` 检查装载顺序。仓库不包含第三方游戏、PDK 或本地流片产物。

## 性能边界

25.2 MHz 时钟下 VGA 每秒刷新 60 次。游戏指令、显存和音频共享串行总线，复杂画面的计算会跨帧，游戏计时也会放慢。测试覆盖了启动、按键、绘图、输出和内存读写，不能代替整局游戏验证或板级时序测试。
