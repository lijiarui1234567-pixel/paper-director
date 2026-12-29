# 执行说明

使用可运行本地命令的电脑。以下路径以安装包根目录为基准，项目路径用绝对路径。Python 3.9+ 和中文字体。依赖安装到项目虚拟环境。优先已有 Chrome、Edge，否则用 Playwright 的 Chromium。

    python -m pip install -r requirements.txt
    python -m playwright install chromium
    python -B scripts/test_install.py

有 Chrome 或 Edge 时可以省略第二步。自检使用临时横版素材验证程序、动效、音轨和无动效计划拦截。自检通过后按每个项目实际内容制作：

    python -B scripts/compose.py rough.mp4 timeline.json preview.mp4 --width 432
    python -B scripts/compose.py rough.mp4 timeline.json final.mp4

每次用新的输出文件名。脚本使用母片尺寸和帧率，支持水平或竖直画幅。用常规恒定帧率、无旋转标记、方形像素、首音轨为同期声的母片。--no-sfx 仅保留原音；--mix 接收与母片等长、包含人声与音效的完整替代音轨。默认在已有音轨上添加素材包里的纸张声。环境变量 IMAGEIO_FFMPEG_EXE 可指定 FFmpeg。

## 分镜协议

UTF-8 JSON。顶层 captions 数组每行 [开始秒,结束秒,原话]，优先短句，一行适合手机阅读。scenes 数组按绝对秒连续覆盖全片。每项必填 start、end、reason（镜头意图）、person、art。用 examples/study.json 查看实际例子。内置动效按 art 字段选择，无需给脚本 JS 文件。

- person 为 full 时可用 clean（保留实拍）、push（缓推）、title（纸片标题）、stamp（红色印章）。后两种须给 title 文本。anchor 是标签中心的横纵比例，可选 detail 第二行和 delay 相对延时。标题默认在上方，按人脸位置调整。
- person 为 off 或 inset 时选 checklist、flow、compare。必填 title 和 items。每项含绝对秒 at 和 label，可选 note、check（打勾绝对秒）、icon（task、work、goal、graph、clock、cross、tick 或省略显示编号）。compare 两项。每项错开出现，场景切换后留出入场时间。密集长列表拆成几镜。竖屏下方有小窗时可用 prompts 按每项给短问题，promptTitle 自定义提示。可选 summary 对象含 at、label，给末尾红章预留空白，只在竖屏下方小窗旁使用。
- inset 另填 box 为 [圆心横比例,圆心纵比例,直径占画面短边的比例]，focus 为按时间排列的 [绝对秒,源裁剪中心横比例,源裁剪中心纵比例,裁剪框边长占短边比例] 数组，至少一项。关键帧线性插值。横屏将小窗安排在左或右；竖屏在上或下，为文字留位。全片均为小窗需注明顶层 continuousInsetReason。

示例为虚构的 4 秒通用学习流程测试时间线，不含真实人像、口播或原片。对其他素材重新填写。镜头名不识别、全片仅 clean 或 push、时间轴不连续时必须按报错修复。检查实际成片，程序检查不代表美术或语义验收。
