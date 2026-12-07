# updater_package 目录

此目录有两个主要用途：

1. 存放 Updater.exe 更新程序
2. 作为升级功能的测试目录

## 文件结构

```text
updater_package/
├── README.md                        # 本文件
├── updater/                         # 生产环境更新程序目录（（打包时需要手动放置））
│   ├── UnitarylabUpdater.exe        # 更新程序
│   └── UpdaterBootstrapper.exe      # Updater自身更新程序
├── dev/                             # 开发环境更新程序目录
│   └── updater/
│       ├── UnitarylabUpdater.exe    # 开发环境更新程序
│       ├── UnitarylabUpdater.exe    # 开发环境Updater自身更新程序
│       └── 其他依赖库（如：Qt）
└── 其他测试生成目录/                   # 动态生成
```

## 使用说明

1. **开发环境**：将开发版本的 updater 程序放入 `dev/updater/` 目录
2. **生产环境**：将生产版本的 updater 程序放入 `updater/` 目录
3. 运行主程序，测试更新检查功能
4. 验证更新程序的启动和执行
