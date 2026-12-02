# project-interview-prep

一个**通用 Agent Skill**：把一个项目整理成一份可直接用于简历和面试复习的 Markdown 文档。

不绑定某个 Agent 平台、不绑定某个技术栈或框架。适用于后端、前端、全栈、AI/Agent、数据、基础设施等项目。

## 它解决什么问题

很多人会做项目，但不会写简历，也不会准备项目面：

- 项目介绍写成流水账
- 亮点写成“用了 XX 框架”
- 难点写成“遇到问题，经过排查解决”
- 面试题只会背通用八股，落不到自己的项目
- 答案太长，背不下来
- 没有数据，或者编数据

这个 skill 会驱动 Agent：

1. 读项目代码/描述，提取事实
2. 可选地搜索牛客、GitHub 面试指南、知乎/掘金/CSDN 等公开面经
3. 归纳高频考察角度
4. 写简历项目块：简介、亮点、难点、个人参与
5. 生成基础题 + 深挖题，答案结论先行、便于背诵
6. 用脚本做结构和质量校验

## 目录结构

```text
Codebase Reading Guide/
├── SKILL.md                          # skill 主体：触发条件、工作流、规则
├── README.md                         # 本文件
├── LICENSE                           # MIT
├── references/
│   └── interview-doc-structure.md    # 文档骨架、模板、题型清单
└── scripts/
    └── verify_interview_doc.py       # 结构/题量/答案/敏感信息校验
```

## 安装

把整个目录放进你的 Agent 支持的 skills 目录即可（只要该 Agent 识别 `SKILL.md`）。

常见方式：

```text
<你的 Agent skills 目录>/
└── project-interview-prep/
    ├── SKILL.md
    ├── README.md
    ├── references/
    └── scripts/
```

如果使用支持 `SKILL.md` 的 Agent 工具，把本目录复制到对应 skills 路径，或让 Agent 直接读取本目录。

## 使用

在目标项目里对 Agent 说：

```text
使用 project-interview-prep，把当前项目整理成一份面试准备文档：
包括简历项目介绍、亮点、难点、个人参与，以及面试官可能问的问题和答案。
目标岗位：{后端/AI Agent/前端/...}，校招/社招：{...}。
输出到 docs/项目面试准备.md，控制在 500 行左右。
```

也可以只让它做其中一部分：

```text
使用 project-interview-prep，只重写简历里的项目亮点和难点，压缩到 8 条以内。
```

```text
使用 project-interview-prep，基于当前代码库，生成 20 道项目深挖题和背诵版答案。
```

## 输出结构

默认输出：

```text
docs/项目面试准备.md
```

固定包含：

1. 一句话定位
2. 简历怎么写（结构 + 原则）
3. 可直接改的简历块
4. 30 秒 / 1 分钟项目介绍
5. 项目亮点展开
6. 项目难点展开（STAR）
7. 个人参与
8. 高频面试题
9. 深挖追问
10. 考前 10 分钟速记
11. 参考来源

## 质量规则

- 不编造功能、指标、用户量、公司
- 没有量化数据就写定性结果，或标 `【按实际填】`
- 亮点 = 技术方案 + 解决问题 + 结果
- 难点 = 约束 + 根因 + 方案 + 结果
- 一条 1-2 行，不写小作文
- 面试题优先项目特有细节，不堆通用八股
- 答案 2-4 句，结论先行
- 没做的明确写“当前未实现/后续”

## 校验

生成后运行：

```bash
python scripts/verify_interview_doc.py docs/项目面试准备.md
```

检查：

- 必需章节是否存在
- 基础题/深挖题数量
- 每道题是否有答案
- 是否有重复题
- 代码围栏是否闭合
- 是否误贴真实密钥
- 简历块条数是否合理
- 是否有未替换占位符

## 参考

`references/interview-doc-structure.md` 提供完整骨架、模板、题型清单和反面示例。

## License

MIT
