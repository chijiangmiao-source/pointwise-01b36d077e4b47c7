# 暗场交接板

从工程根目录用 Python 3.9 或更高版本运行。设备后端使用本地 POSIX 文件、单字访问互斥和持久写。无需另行安装包。`.pointwise-runtime.json` 的 setup 是准备命令列表，verify 运行完整回归，demo 运行带实际读回的现场演练。

站内入口是 `Station(directory)`。一个站目录同时由一个采集站拥有。`accept(number, raw)` 签收一片，片号为递增的正整数，最大为 2**62-1。`snapshot()` 返回不可变采样，空站返回 None。`compact()` 交出开办时的采样，返回交出的片号，空站返回 None。两次交片之间可以签收多片，也可以没有新采样。采样线程和交片线程可以并行。断电后的接班顺序是重新打开站目录，再接上读头。

`Head(board_path)` 只连接板设备。一次开机使用一只读头。`trigger()` 在控制窗口内领取，空板返回 None。否则取得有 `number` 的读点，用 `finish()` 顺读完整片，返回含 `number`、`raw`、`span` 的读数。前一读点消费完再触发。站内文件由采集站独占，读头只能经板设备访问。板文件固定为64字节控制区和32768字节片区，八个控制字上电初值均为零。每个控制字访问独立原子并持久，片区的前后4096字节分别完成实际 I/O。开机保留板内容。

`Station` 和 `Head` 的可选 `after(event)` 参数是台架在单次访问完成后的调度回调。`plate.write.half` 在新片前4096字节已持久时触发，`delivered` 在本次交付已持久、调用尚未返回时触发。读设备报告 `word.read`、`word.write`、`word.exchange` 和 `plate.read.half` 等事件。调度器可在回调中暂停相应端。`Head.last_meter` 给出本次实际控制访问和顺读字节数。

`python3 -m darkfield.demo` 在临时站目录运行，读到现场已知偏差时照实显示，接着执行两个强停场景。`python3 -m darkfield.demo --check` 对相同观测施加正确业务断言，遇到已知混片以非零状态结束。`python3 -m unittest -v tests.test_normal` 单独运行普通业务回归。`python3 -m unittest discover -v` 包含事故回归。超时、异常退出或没有收到预定的中断事件属于夹具错误。
