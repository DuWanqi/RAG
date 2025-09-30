# 项目使用教程

## 环境准备

在开始使用本项目之前，请确保您已经安装了以下软件：

1. Python 3.8 或更高版本
2. pip 包管理器

## 安装步骤

### 1. 克隆项目

```bash
git clone https://github.com/example/project.git
cd project
```

### 2. 创建虚拟环境

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或者在Windows上
venv\Scripts\activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

## 基本使用

### 启动服务

```bash
python main.py
```

### 配置文件

项目配置文件位于 `config/settings.py`，主要配置项包括：

```python
# 数据库配置
DATABASE_URL = "sqlite:///./test.db"

# API配置
API_HOST = "0.0.0.0"
API_PORT = 8000

# 日志配置
LOG_LEVEL = "INFO"
```

### 自定义配置

您可以通过环境变量覆盖默认配置：

```bash
export API_PORT=8080
export LOG_LEVEL=DEBUG
```

## API使用示例

### Python客户端示例

```python
import requests

# 创建用户
response = requests.post('http://localhost:8000/api/users', json={
    'username': 'alice',
    'email': 'alice@example.com',
    'password': 'password123'
})

print(response.json())
```

### JavaScript客户端示例

```javascript
// 查询用户
async function getUser(userId) {
    const response = await fetch(`http://localhost:8000/api/users/${userId}`);
    const user = await response.json();
    return user;
}

// 使用示例
getUser(123).then(user => {
    console.log(user);
});
```

## 常见问题

### 1. 如何重置数据库？

```bash
python manage.py reset_db
```

### 2. 如何运行测试？

```bash
python -m pytest tests/
```

### 3. 如何查看日志？

日志文件默认存储在 `logs/app.log` 中。

## 进阶使用

### 插件开发

您可以通过创建插件来扩展项目功能：

```python
from core.plugin import BasePlugin

class MyPlugin(BasePlugin):
    name = "my_plugin"
    
    def on_startup(self):
        print("插件已启动")
        
    def on_shutdown(self):
        print("插件已关闭")
```

### 性能优化

1. 使用连接池管理数据库连接
2. 启用API响应缓存
3. 配置CDN加速静态资源访问