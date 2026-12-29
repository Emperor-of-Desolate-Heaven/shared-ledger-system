# 实验四 软件分析，测试，修复

### 一. 软件分析

1. 静态分析工具 -- Pylint
   静态分析程序中存不存在缺陷
   结果见[pylint_result.txt](Pylint\pylint_result.txt)
2. ESBMC --**形式化验证 / 有界模型检查**
   * 对断言做形式化验证，尝试覆盖所有可能路径，证明成立或给出反例
   * 但是有局限，他不能直接验证`model/ledger_record.py`需要先转换成 [state_model_plain.py](ESBMC/state_model_plain.py) 这种纯整数 + `if/elif` 的模型，再交给 ESBMC
   * 结果见[esbmc_defective.txt](ESBMC\esbmc_defective.txt)

### 二. 软件测试

1. 单元测试与覆盖率分析
   实验三已经生成了部分测试文件，这里以model逻辑测试为例
   覆盖率分析报告：[分析结果](unit_test/coverage_html/index.html)
2. 集成测试
   选择 `tests/test_record_flow.py` 作为一组集成测试，运行：

```powershell
py -3.13 -m unittest tests.test_record_flow -v
```

结果：

```text
Ran 21 tests in 41.253s
OK
```

覆盖模块包括：

```text
auth_service
ledger_service
member_service
record_service
audit_service
settle_service
stats_service
ledger_dao / membership_dao / record_dao / template_dao
model 层
MySQL
```

3. 持续集成测试
   为你的项目配置持续集成流程。当代码推送到代码仓库时，自动执行所有单元测试

      工作流文件：`.github/workflows/ci.yml`，副本见 `test/ci.yml`。

     主要配置：

- push 到 `main`、向 `main` 发 Pull Request、手动触发；
- 使用 MySQL 8.0 服务容器；
- 安装 Python 3.13 和 PyMySQL；
- 用 `code/schema.sql` 初始化数据库；
- 在 `code` 目录执行全部测试。


运行地址：

```text
https://github.com/Emperor-of-Desolate-Heaven/shared-ledger-system/actions/runs/49203775658
```
