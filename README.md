# BatchSQL-Drawingguard

基于 Python + SQL 的图纸下发校验与版本管控工具。

该工具通过文件哈希比对与数据库记录，自动拦截版本冲突的图纸文件，辅助人工核对流程，消除因误用旧版或错误图纸导致的产线风险。同时使用批处理脚本作为历史版本标记工具，支持本地 SQLite 演示与内网 SQL Server 生产环境双模式。

## 项目背景

在机械设计与制造过程中，图纸更新频繁，下发环节常因人为疏忽而导致：

- 同名但版本错误的图纸被误发至生产端；
- 已下发的图纸未标记，造成重复下发或遗漏；
- 多部门协同下，无统一的版本记录与回溯机制。

传统做法依赖人工对照检查，效率低且易出错。本工具通过自动计算图纸文件哈希并与数据库历史记录比对，在文件拷贝前完成版本校验，发现冲突立即拦截，确保下发的始终是经确认的正确版本。

## 核心功能

- **版本校验与拦截**  
  对每一份待下发图纸计算 MD5 哈希，查询数据库该零件的历史记录，若存在同名但哈希不同的版本则判定为冲突并拦截，避免错误覆盖。

- **双模式数据库适配**  
  - 演示模式：使用 SQLite 本地数据库，无需外部依赖，适合功能演示与开发调试。  
  - 生产模式：连接内网 SQL Server（或其他数据库），通过配置文件管理连接信息，适配企业实际环境。

- **自动标记与记录**  
  校验通过的图纸在拷贝后自动写入数据库，记录文件名、路径、哈希值及下发时间，形成完整的版本日志。

- **图形化操作界面**  
  提供简单的 Tkinter 界面，选择源文件夹和目标目录后一键启动校验下发，操作日志实时显示。

## 技术架构

- 语言：Python 3.7+
- GUI：Tkinter（内置）
- 数据库：SQLite（演示）/ SQL Server（生产，通过 pymssql）
- 文件校验：MD5 哈希（hashlib）
- 配置管理：configparser（读取 .ini 文件）

## 目录结构

```
batch-drawing-guard/
├── config.ini           # 数据库配置模板
├── db_config.py                 # 数据库连接工厂
├── sql_helper.py                # 数据库操作封装
├── init_db.sql                  # SQLite 表结构初始化脚本
├── gui.py                       # 主程序（图形界面）
├── 图纸下发标记.bat             # 原有批处理：标记“已下发”
├── 同步更新文件夹.bat           # 原有批处理：同步资料文件夹
├── requirements.txt             # Python 依赖列表
├── .gitignore                   # 忽略 config.ini 等敏感文件
└── README.md
```

## 快速开始（演示模式）

1. **克隆仓库**
   ```bash
   git clone https://github.com/MrKedow/BatchSQL-Drawingguard
   cd BatchSQL-Drawingguard
   ```

2. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **配置**  
   复制 `config.ini`，保持默认 SQLite 设置即可：
   ```ini
   [database]
   type = sqlite
   sqlite_path = drawing.db
   ```

4. **运行**
   ```bash
   python gui.py
   ```
   在界面中选择源图纸文件夹和目标下发目录，点击“开始下发校验”即可。

## 生产环境部署（内网 SQL Server）

### 前提条件
- 拥有内网 SQL Server 实例的只读或读写权限，并已创建存储图纸版本记录的表。
- 客户端机器可访问数据库服务器的 IP 和端口。

### 步骤

1. **安装 SQL Server 驱动**  
   ```bash
   pip install pymssql
   ```
   若使用 pyodbc，可修改 `db_config.py` 中的连接实现。

2. **创建数据库表**  
   在目标数据库中执行以下 SQL（由 DBA 或授权用户操作）：
   ```sql
   CREATE TABLE drawings (
       id INT IDENTITY(1,1) PRIMARY KEY,
       part_name NVARCHAR(255) NOT NULL,
       file_path NVARCHAR(500) NULL,
       file_hash NVARCHAR(32) NOT NULL,
       release_time DATETIME DEFAULT GETDATE()
   );
   ```

3. **配置连接**  
   编辑 `config.ini`：
   ```ini
   [database]
   type = sqlserver
   host = 192.168.1.50
   port = 1433
   database = DrawingDB
   username = drawing_user
   password = your_real_password
   ```

4. **运行**  
   ```bash
   python gui.py
   ```
   程序将自动连接内网数据库，所有校验逻辑与演示模式一致。

### 安全说明
- 建议为校验操作创建单独的数据库账号，赋予仅对 `drawings` 表的 SELECT 和 INSERT 权限。
- 网络层面应确保客户端与服务器之间的通信经过防火墙许可，必要时采用 VPN 或 TLS 加密。

## 工作流程

1. 用户通过界面或命令行启动校验。
2. 程序遍历源目录中的所有图纸文件（支持 .dwg, .exb, .dxf, .pdf 等常见格式）。
3. 对每个文件：
   - 提取零件名（文件名不含扩展名）。
   - 计算文件 MD5 哈希。
   - 查询数据库该零件的最新记录。
   - 若未查到记录 -> 判定为全新零件，允许下发。
   - 若查到记录且哈希相同 -> 判定未变更，跳过。
   - 若查到记录但哈希不同 -> 判定版本冲突，拦截并记录错误。
4. 无冲突的文件被拷贝至目标目录，并在数据库中插入下发记录。
5. 完成后弹出汇总提示，若有冲突则明确警告。

## 依赖项

参见 `requirements.txt`：

```
pymssql>=2.2.0
```

若仅使用演示模式，无需额外安装（仅依赖 Python 标准库）。