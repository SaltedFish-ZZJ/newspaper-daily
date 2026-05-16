# 信息-机会管道系统

自动收集、分析信息，识别可转化为经济收益的"套利机会"。

## 系统架构

```
newspaper-daily/
├── sources/                    # 信息源
│   ├── newspapers/             # 国内报纸抓取器
│   │   ├── base.py             # 基础抓取器
│   │   ├── beijing.py          # 北京日报
│   │   ├── jiaoyu.py           # 中国教育报
│   │   ├── people_epaper.py    # 人民日报电子报
│   │   ├── cankao.py           # 参考消息
│   │   ├── nanfang.py          # 南方周末
│   │   ├── zhongqing.py        # 中国青年报
│   │   └── workers.py          # 工人日报
│   └── signals/                # 机会信号源（待实现）
│       ├── github_trending.py  # GitHub趋势
│       ├── boss_zhipin.py      # 招聘网站
│       └── v2ex.py             # 技术社区
├── analysis/                   # 分析模块
│   ├── filter.py               # 机会过滤规则
│   ├── entity_extractor.py     # 实体提取
│   ├── topic_classifier.py     # 主题分类
│   ├── entity_index.py         # 实体索引生成
│   └── formatter.py            # 格式化输出
├── output/                     # 输出目录
│   ├── news/                   # 报纸日报
│   └── opportunities/          # 机会报告
├── config.py                   # 配置文件
├── main.py                     # 主程序
└── run.bat                     # 启动脚本
```

## 使用方法

### 1. 启动 RSSHub (需要VPN)
```bash
cd /d D:\RSSHub
set NODE_ENV=production
set PORT=1200
node dist/index.mjs
```

### 2. 运行报纸抓取
双击 `run.bat` 或命令行：
```bash
python main.py
```

### 3. 查看结果
- 报纸日报：`output/news/`
- 机会报告：`output/opportunities/`（待实现）

## 支持的报纸

| 报纸 | 抓取方式 | 状态 |
|------|---------|------|
| 北京日报 | HTML | ✅ 正常 |
| 中国教育报 | HTML | ✅ 正常 |
| 人民日报电子报 | HTML | ✅ 正常 |
| 参考消息 | RSSHub | ✅ 正常 |
| 南方周末 | RSSHub | ✅ 正常 |
| 中国青年报 | HTML | ✅ 正常 |
| 工人日报 | HTML | ✅ 正常 |

## 机会过滤规则

系统基于用户能力画像，对信息源进行四维度评分：
- **能力匹配** (0-3分)：现有技能能否实现
- **收益杠杆** (0-3分)：直接/间接变现潜力
- **时效性** (0-3分)：市场时机是否合适
- **付费意愿** (0-3分)：用户是否愿意付费

**总分 = 能力匹配 × 收益杠杆 × 时效性 × 付费意愿**
- ≥36分：立即行动
- 18-35分：先做最小原型验证
- ≤17分：忽略

## 依赖
- Python 3.13
- requests
- beautifulsoup4 (html.parser)

## 未来计划
- [ ] 接入GitHub Trending信号源
- [ ] 接入招聘网站信号源
- [ ] 接入V2EX/知乎技术社区
- [ ] 机会报告自动生成
- [ ] Windows定时任务自动化
- [ ] 跨报纸去重
- [ ] 更多报纸支持