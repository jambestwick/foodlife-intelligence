# 智能食品质量与保质期管理系统 V1.0 操作手册



用于记录食品冷链温度、计算经验型等效温度暴露和按批次管理超温复核事项。



## 1 安装与启动

Python 3.11 或以上。解压后双击 Windows start.bat，或运行 python start.py。Linux/macOS 可执行 sh start.sh。默认浏览器地址 http://127.0.0.1:8765。另一个系统同时运行时可使用 --port 8766。

独立安装：python start.py --install-dir <新的空目录> --install-only。完成后在安装目录启动。默认版只使用 Python 标准库。

## 2 业务操作

在左侧业务分析选择类型，载入模拟示例或导入 JSON。可在可视化表单修改字段、删除或添加列表记录，也可展开高级编辑修改 JSON。执行分析并保存后会产生报告。



## 3 单批次暴露核算

observations 每条包含带时区的 ISO-8601 timestamp 和 temperature_c。以 reference_c 为参考温度，q10 为正经验系数，allowed_max_c 为复核阈值。至少两条时间严格递增的记录。

对相邻采样间温度作线性插值，积分 Q10 暴露速率，累计高于阈值的时间。返回等效暴露小时、估算超温分钟及复核标记。

8 条示例温度记录得到 8.0884 等效暴露小时和 180 分钟估算超温时间，触发复核。

真实运行证据：evidence_local/temperature-report.json；temperature-input.html；temperature-result.html。



## 4 多批次冷链复核

batches 包含 batch_id 和各自的 observations。所有批次共享参考温度、Q10 和超温阈值。批次编号唯一。

逐批调用温度暴露计算，分别返回超温复核、未检测到超温或数据不足/无效状态。

4 个示例批次中 2 个需超温复核，0 个数据异常。B001 估算超温 180 分钟，B003 230 分钟。

真实运行证据：evidence_local/batches-report.json；batches-input.html；batches-result.html。



## 历史和数据备份

进入历史记录，查询、复用、导出或删除指定报告。关停软件后备份 data/workbench.sqlite3。本地工作台只绑定 127.0.0.1。

## 使用边界

Q10 为经验型暴露指标。软件不能判断食品安全、新鲜度和剩余保质期，不能用于延长食品保质期。可选巡检照片质量模块只处理照片技术质量，不判断食品质量。

未经现场验证，不能将模拟验收结果作为行业准确率。

## 验收截图与报告

实际截图见 GitHub Actions https://github.com/jambestwick/foodlife-intelligence/actions/runs/51871579536 的 v1.0-browser-evidence artifact。软著交付 ZIP 含截图及操作说明书 PDF。
