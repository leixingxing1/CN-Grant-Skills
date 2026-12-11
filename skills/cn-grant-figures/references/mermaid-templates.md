# Mermaid 模板

复制代码块中的内容，粘贴到 Mermaid Live Editor、Typora、语雀、飞书文档等支持 Mermaid 的工具中即可渲染。把方括号中的文字替换为你的内容；节点内用 <br/> 换行。

## 1. 经典技术路线图（自上而下）

```mermaid
flowchart TB
    Q["关键科学问题<br/>［一句话问题］"]:::q
    subgraph C1["研究内容一：［名称］"]
        direction TB
        C1a["［方法或实验］"] --> C1b["［得到什么］"]
    end
    subgraph C2["研究内容二：［名称］"]
        direction TB
        C2a["［方法或实验］"] --> C2b["［得到什么］"]
    end
    subgraph C3["研究内容三：［名称］"]
        direction TB
        C3a["［方法或实验］"] --> C3b["［得到什么］"]
    end
    Q --> C1
    Q --> C2
    C1b --> C3a
    C2b --> C3a
    C3b --> G["研究目标<br/>［揭示／建立……］"]:::g
    C3b -.反馈修正.-> C1a
    classDef q fill:#dbeafe,stroke:#1d4ed8,color:#0f172a
    classDef g fill:#dcfce7,stroke:#15803d,color:#0f172a
```

## 2. 研究内容递进关系图（现象 → 机制 → 调控）

```mermaid
flowchart LR
    A["研究内容一<br/>规律刻画"] --> B["研究内容二<br/>机制解析"] --> C["研究内容三<br/>调控与验证"]
    C -.验证结果回馈.-> B
```

## 3. 机制假说示意图（医学、生命科学）

```mermaid
flowchart LR
    S["刺激或病理因素<br/>［如：慢性炎症］"] --> M1["分子A 上调"]
    M1 --> M2["通路B 激活"]
    M2 -.本项目拟验证.-> P["表型C<br/>［如：纤维化加重］"]
    I["干预：抑制A"] -.预期阻断.-> M2
    classDef hyp stroke-dasharray: 5 5
    class P hyp
```

## 4. 工程或方法流程图（信息、工程）

```mermaid
flowchart TB
    D["数据或实验<br/>［来源、规模］"] --> F["特征或机理建模<br/>［方法］"]
    F --> A["算法或调控方法<br/>［核心创新］"]
    A --> V{"验证指标达标？<br/>［基线对比］"}
    V -- 是 --> R["应用验证<br/>［场景］"]
    V -- 否 --> F
```

## 5. 管理研究框架图

```mermaid
flowchart TB
    P["现实管理问题"] --> T["理论缺口"]
    T --> H1["研究内容一<br/>机制识别"]
    T --> H2["研究内容二<br/>边界条件"]
    H1 --> M["方法：调查、实验、计量或优化模型"]
    H2 --> M
    M --> O["理论贡献与管理启示"]
```

## 6. 人文社科研究框架图（国社科、教育部）

```mermaid
flowchart TB
    Q["核心问题"] --> K["核心概念界定"]
    K --> P1["第一部分：［……］"]
    K --> P2["第二部分：［……］"]
    K --> P3["第三部分：［……］"]
    P1 --> R["结论与对策"]
    P2 --> R
    P3 --> R
```
