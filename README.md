
# 自动遍历采样器调度器 / Auto Sampler Scheduler Generator

![界面截图](images/screenshot-1754745599873.png)
![生成效果](images/composite_6combinations_1-0001--1-1girl,(solo),score_9,score_8_up,score_7_up,best%20quality,masterpiece,source_anime,[photo,%201girl,%20real,%20eye_focus,%20ultrarealistic,.jpg)

## 中文说明

本脚本为 Stable Diffusion WebUI 扩展，支持自动遍历所有可用采样器与调度器组合，批量生成图片，便于横向对比和测试。支持中英文界面自动切换。

### 主要功能
- 自动检测所有可用采样器和调度器
- 批量生成所有（或自选）组合的图片
- 可选合成对比大图，便于一图横向对比
- 支持组合间暂停、强制中止/跳过
- 生成后自动恢复原始设置
- 多语言界面（自动识别系统语言）

### 使用方法
1. **必须**将 `auto_sampler_scheduler_generator.py` 放入 SD WebUI 的 `scripts` 文件夹（仅支持此路径，放在 `extensions` 文件夹将无法被识别）。
2. 重启 WebUI。
3. 在脚本下拉菜单选择“自动遍历采样器调度器”。
4. 勾选需要测试的采样器和调度器。
5. 配置合成、暂停等选项，点击开始生成。
6. 合成图片和所有结果会保存在输出目录。

---

## English

This extension script for Stable Diffusion WebUI allows you to automatically traverse all available sampler and scheduler combinations, generating images for each combination with your current settings. It supports multi-language (English/Chinese) and provides a user-friendly interface for batch testing and comparison.

### Features
- Automatically detects all available samplers and schedulers
- Batch generates images for all (or selected) combinations
- Optionally merges results into composite images for easy comparison
- Pause between combinations, force stop/skip controls
- Restore original settings after generation
- Multi-language UI (auto-detects system language)

### How to Use
1. **You must** place `auto_sampler_scheduler_generator.py` in the `scripts` folder of SD WebUI (only this path is supported; putting it in `extensions` will not work).
2. Restart the WebUI.
3. In the script dropdown, select "Auto Sampler Scheduler Generator".
4. Select the samplers and schedulers you want to test.
5. Configure options (composite, pause, etc.), then start generation.
6. Composite images and all results will be saved in your output directory.

---

## License
See [LICENSE](LICENSE) for details.
