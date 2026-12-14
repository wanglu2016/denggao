# 登高　·　杜甫

**[进入夔峡](https://wanglu2016.github.io/denggao/#world)　　[看一分钟短片](https://wanglu2016.github.io/denggao/#film)　　[逐句入景](https://wanglu2016.github.io/denggao/#read)　　[轻量漫游](https://wanglu2016.github.io/denggao/#lite)**

[![杜甫在风中俯瞰长江。点图打开作品。](cover.jpg)](https://wanglu2016.github.io/denggao/)

**站在高台上，能看清一只船。站在船上，能看清台上的人吗？**

点开 [舟台相望](https://wanglu2016.github.io/denggao/#pair)，时间停在第 22 秒。左边从诗人眼前望向船，右边从船头回看。慢慢拖动「升高」，只抬起回看的那台相机。先出现的是人、树，还是地上的叶子？这两幅画面用了不同的焦距，方便找人。左右画面里的物体大小不能直接拿来比较。

再看 [一叶入盏](https://wanglu2016.github.io/denggao/#leaf)。一片红叶从枝头的高度落下，擦过诗人身后，最后落在一只空盏里。前面有无边、不尽、万里、百年，到末尾，只余一只手能握住的东西。

## 诗中八景

| 诗句 | 从这个镜头进去 | 诗句 | 从这个镜头进去 |
| --- | --- | --- | --- |
| 风急天高猿啸哀 | [03 秒 · 树梢](https://wanglu2016.github.io/denggao/#take=3) | 万里悲秋常作客 | [33 秒 · 孤帆](https://wanglu2016.github.io/denggao/#take=33) |
| 渚清沙白鸟飞回 | [10 秒 · 江渚](https://wanglu2016.github.io/denggao/#take=10) | 百年多病独登台 | [42 秒 · 回望](https://wanglu2016.github.io/denggao/#take=42) |
| 无边落木萧萧下 | [16 秒 · 枫叶](https://wanglu2016.github.io/denggao/#take=16) | 艰难苦恨繁霜鬓 | [47 秒 · 霜鬓](https://wanglu2016.github.io/denggao/#take=47) |
| 不尽长江滚滚来 | [26 秒 · 随舟](https://wanglu2016.github.io/denggao/#take=26) | 潦倒新停浊酒杯 | [54 秒 · 新停](https://wanglu2016.github.io/denggao/#take=54) |

- 在播放器里拖到喜欢的一帧，点「从这一帧进入三维」。拖动环顾、滚轮前后，或用 WASD 移动、Q 和 E 升降，按 Shift 加速。手机长按方向键。点「复位」回到机位，点「电影」跟随原片运镜。
- 空格暂停或继续，左右方向键前后移一帧，H 隐藏控件。暂停后仍能飞行。点诗句跳转。开启声音会播放合成的立体声声轨，声音按电影时间安排，不随漫游位置改变。
- 进入三维需 WebGL 2 和浏览器的 gzip 流解压支持。首次载入约 18 MB 的场景和纹理。轻量模式降低分辨率，省去部分远山与山林，下载量相同。不支持三维的设备可以直接看片。
- 漫游相机可以穿过物体。山外、崖底和极近处能看到模型边界。船、鸟、衣摆与风中的叶子有动画，诗人驻足扶杖，脸部没有表情动画。

## 原件

[主画 PNG](Denggao.png)　·　[下载 4K 原片 MP4](https://github.com/wanglu2016/denggao/releases/download/v1.0/Denggao.mp4?v=4k)　·　[下载 Blender 工程](https://github.com/wanglu2016/denggao/releases/download/v1.0/Denggao.blend)　·　[发行页](https://github.com/wanglu2016/denggao/releases/tag/v1.0)

主画依据三维高台机位，以 AI 重绘为绢本设色风格。原片从三维网格逐帧渲染，原生 4K UHD（3840 × 2160），每秒 24 帧，60 秒共 1440 帧。网页在线播放保留 720p 版本。两者都带诗句和原创合成声景，猿啸为拟音。

工程用 Blender 4.3.2 构建，包含 9 个分镜、3 个备用机位、形态键和打包音轨。打开时停在结尾的远景。回到第 1 帧后按空格播放，第 1292 帧看空盏。影片和网页共用几何数据与 GLSL 着色器。Blender 中的水面、雾和部分风动是可编辑的近似，直接按 F12 使用 Cycles，出图与成片有差别。

## 依据和想象

诗文和创作背景见[中国孔子网《登高》](https://www.chinakongzi.org/kzsf/wxxs/zuozhe/dufu/200705/t20070525_30717.htm)。这里取大历二年（767）夔州秋日作背景。高台离江面 48 米是构图设定。地形、光线、人物外貌、服饰、行船、空盏及落叶的轨迹都是创作，无法据此确定杜甫曾站在哪一处高台。

## 本地运行与重建

在仓库根目录启动静态服务器，打开 http://localhost:8080/ 。推荐使用支持 Range 的服务器以便影片拖动。浏览器按编号拼接五段山体数据，解压后按 scene.json 读取网格。无外部脚本、账号或密钥。

```bash
python3 -m http.server 8080
```

重建使用 Linux、Python 3.12、NumPy、SciPy、Pillow、ModernGL、Mesa EGL、FFmpeg（含 libass 和 libx264）、Noto Serif CJK SC 与 Blender 4.3.2。以下命令在最新版 main 分支的仓库根目录内执行，父目录用于容纳中间文件及原件。发行页的 v1.0 源码快照保留首发版的渲染设置。

```bash
mkdir -p ../frames-4k
cat ridge-0{0,1,2,3,4} > gorge.gz
python3 src/music.py
ffmpeg -y -i ../sound.wav -c:a aac -b:a 160k sound.m4a
blender -b --factory-startup -Y --python-exit-code 1 -P src/blend.py
python3 src/movie.py
python3 src/finish.py
```

原片由独立渲染器输出到 `../Denggao-4K.mp4`。Blender 工程保留原来的预览设置，不参与这条 4K 输出流程。渲染中断后，沿用同一个目录重跑最后两条命令即可。渲染器核对输入文件和已完成镜头，避免混入旧分辨率的缓存。

若要改建场景，用 `python3 src/build.py` 生成网格与纹理，替代上面的拼接步骤。重新分段可用 `split -b 3700000 -d gorge.gz ridge-`，段数改变时同步修改 gorge.js。修改几何或镜头后要用新的空帧目录，渲染器会跳过已有的完整镜头。生成器、电影和网页同源，手动修改 .blend 不会自动回写网页。主画是独立插画，无法用这些命令重新生成。
