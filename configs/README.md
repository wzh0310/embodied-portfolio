# configs —— 作品集站点配置

`configs/default.yaml` 由根目录 `demo.py` 读取，只有本地预览相关参数：

| 参数 | 含义 | 可调范围 |
|---|---|---|
| `demo.host` | 监听地址 | `127.0.0.1`（本机）/ `0.0.0.0`（局域网或容器端口映射） |
| `demo.port` | 监听端口 | 1~65535，被占用时换一个 |
| `demo.site-dir` | 站点根目录（相对仓库根） | 需包含 `index.html` |

```bash
python demo.py --dry-run      # 只打印预览地址
python demo.py --port 8080    # 临时覆盖端口
python demo.py --config configs/my.yaml
```

静态站点只用 Python 标准库，无需安装第三方依赖；配置文件用内置极简解析器读取。
