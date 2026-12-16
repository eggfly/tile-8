# TILE-8 引脚级测试

使用 Python 3.11、Icarus Verilog 和本目录的依赖。

```sh
python -m pip install -r requirements.txt
make clean && make
python -m cocotb_tools.check_results results.xml
```

门级测试使用同一测试台。将官方 GDS 工作流的 tt_submission 中的顶层 Verilog 复制为本目录下的 `gate_level_netlist.v`，设置 `PDK_ROOT` 和 `PDK=ihp-sg13cmos5l` 后运行 `make clean && make GATES=yes` 并检查 results.xml。

测试台从引脚模拟 23LC1024 的四线顺序读写，检查总线方向和事务长度。微程序从 SRAM 取指，诊断程序检查键码 4、画出单个逻辑像素并设置声音计时器。对照一个完整显示帧的 420,000 个时钟周期，检查同步、消隐、放大后的 8×8 色块、声音引脚翻转及复位和去选时的高阻状态。
