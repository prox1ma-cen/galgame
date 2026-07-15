"""批量生成配音 v001-v053，带情感 SSML"""
import asyncio, os, re, sys

VOICES = {
    '张聃轩': 'zh-CN-YunyeNeural', '聿景鹭': 'zh-CN-XiaochenNeural',
    '高梦抒': 'zh-CN-XiaomoNeural', '郭梓成': 'zh-CN-XiaoyiNeural',
    '任家熠': 'zh-CN-XiaoxuanNeural', '秦破军': 'zh-CN-YunxiaNeural',
    '陈浩': 'zh-CN-YunyangNeural', '数学老师': 'zh-CN-YunjianNeural',
    '暗影议员A':'zh-CN-YunzeNeural','暗影议员B':'zh-CN-YunjianNeural',
    '暗影议员C':'zh-CN-YunzeNeural','暗影议长':'zh-CN-YunxiaNeural',
}

def detect_prosody(speaker, text):
    t = text
    if re.search(r'混蛋|可恶|该死|杀|毁掉|不惜代价', t):
        return 'rate="+15%" pitch="+10Hz"'
    if re.search(r'！！！|啊啊啊', t):
        return 'rate="+12%" pitch="+8Hz"'
    if re.search(r'怎么可能|？！|\?!', t):
        return 'rate="+10%" pitch="+5Hz"'
    if re.search(r'危险|小心|快跑|快走|快出去', t):
        return 'rate="+12%" pitch="+3Hz"'
    if re.search(r'好吵|好痛|控制不住|醒醒|不要|住手', t):
        return 'rate="-10%" pitch="-5Hz"'
    if re.search(r'^……|……$', t) and len(t) < 15:
        return 'rate="-15%" pitch="-8Hz"'
    if re.search(r'哈哈|太好了|真棒|厉害|有趣|终于|等到了', t):
        return 'rate="+12%" pitch="+8Hz"'
    if re.search(r'欢迎|加入|来吧|期待|找到', t):
        return 'rate="+5%" pitch="+3Hz"'
    if speaker in ('高梦抒', '暗影议长', '暗影议员A', '暗影议员B', '暗影议员C'):
        return 'rate="-5%" pitch="-8Hz"'
    return 'rate="+0%" pitch="+0Hz"'

# All lines extracted from game
LINES = [
    ('v001','数学老师','张聃轩！'),
    ('v002','数学老师','你来回答这道空间坐标变换的题目。'),
    ('v003','张聃轩','啊，好的，老师。'),
    ('v004','张聃轩','这是什么……好美……'),
    ('v005','秦破军','这个波动……空间系……不，是更纯粹的空间本源之力！'),
    ('v006','秦破军','五十年了。从二十岁等到七十岁，整整五十年。终于等到了。'),
    ('v007','秦破军','空间系SSS。代号「虚空之主」。预言中的第七人，出现在天京了。'),
    ('v008','暗影议员A','SSS级空间波动，已确认。位置在天京市第一中学教学楼三层。'),
    ('v009','暗影议员B','强度评级……超出测量仪上限。推测为初次觉醒爆发。'),
    ('v010','暗影议员C','必须在星辰学院之前控制住目标。SSS级的力量如果不能为我们所用——'),
    ('v011','暗影议长','那就必须在他成长起来之前，毁掉。'),
    ('v012','暗影议长','启动「斩首计划」。派三名S级执行者。不惜代价。'),
    ('v013','聿景鹭','这股力量……不可能……'),
    ('v014','聿景鹭','这个方向……是高三三班。张聃轩的班级？！'),
    ('v015','聿景鹭','不……不会吧？！张聃轩？！那个连体育课八百米都跑不动的张聃轩？！'),
    ('v016','高梦抒','目标确认。张聃轩，男，十八岁。此前无任何觉醒迹象。'),
    ('v017','高梦抒','觉醒类型：空间系。评级——'),
    ('v018','高梦抒','SSS。'),
    ('v019','高梦抒','请指示。'),
    ('v020','高梦抒','我只是路过。'),
    ('v021','张聃轩','空间……折叠……'),
    ('v022','张聃轩','好吵！！！'),
    ('v023','聿景鹭','聃轩！！停下来！！！'),
    ('v024','聿景鹭','张聃轩！你给我醒醒！！'),
    ('v025','张聃轩','雨……薇……？'),
    ('v026','张聃轩','你……是……'),
    ('v027','聿景鹭','你……刚才是你出手的？是你让他停下来的？'),
    ('v028','陈浩','喂喂喂！老张？！你还好吗？！'),
    ('v029','张聃轩','这里是……'),
    ('v030','秦破军','星辰学院。你已经睡了三天了。'),
    ('v031','秦破军','醒了就好。自我介绍一下——秦破军，星辰学院现任院长。'),
    ('v032','秦破军','SSS级空间异能者，十七岁的张聃轩。'),
    ('v033','秦破军','你知不知道，在你觉醒之后的三天内，发生了什么？'),
    ('v034','张聃轩','……'),
    ('v035','秦破军','全球七大地震带同时监测到异常空间波动。国际空间站观测到你释放的能量扭曲了方圆三百公里的大气层。'),
    ('v036','秦破军','联合国紧急召开了三次闭门会议。十二个国家的异能组织都派了人赶往天京。'),
    ('v037','秦破军','而且——暗影议会已经派出了三名S级暗杀者来取你的命。'),
    ('v038','张聃轩','S级？三名？'),
    ('v039','秦破军','怕了？放心，在星辰学院里，没人能动你一根头发。'),
    ('v040','秦破军','张聃轩，欢迎来到真正的世界。星辰学院，欢迎你的加入。'),
    ('v041','郭梓成','爷爷！他就是那个SSS级的新生吗？'),
    ('v042','秦破军','梓成，让你在外面等着……'),
    ('v043','郭梓成','看起来也没有很厉害嘛～'),
    ('v044','张聃轩','你是谁啊？！'),
    ('v045','秦破军','咳。这位是我的孙女，郭梓成。S级光系异能者。你们以后会是同学。'),
    ('v046','郭梓成','喂，张聃轩！听说你能折叠空间？'),
    ('v047','郭梓成','那你能帮我把作业本从宿舍瞬间传过来吗？我今天早上忘带了——'),
    ('v048','郭梓成','开个玩笑啦。'),
    ('v049','郭梓成','不过说真的——我很期待跟你交手看看。SSS对S，应该会很有趣吧？'),
    ('v050','任家熠','终于，找到了。'),
    ('v051','任家熠','这里的空气……与我们那个世界不同。但空间的味道是一样的。他的味道。'),
    ('v052','任家熠','千年之约，今日终至。虚空之主……'),
    ('v053','任家熠','你可还记得……我们在时间尽头许下的约定？'),
]

async def gen_all():
    os.makedirs('voice', exist_ok=True)
    total = len(LINES)
    done = 0

    for vid, speaker, text in LINES:
        out = f'voice/{vid}.mp3'
        if os.path.exists(out) and os.path.getsize(out) > 100:
            done += 1
            continue

        voice = VOICES.get(speaker, 'zh-CN-YunyangNeural')
        prosody = detect_prosody(speaker, text)
        clean = re.sub(r'[（(].*?[）)]', '', text)
        ssml = f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="zh-CN"><prosody {prosody}>{clean}</prosody></speak>'

        pct = (done + 1) / total * 100
        bar = '█' * int(pct/2) + '░' * (50 - int(pct/2))
        print(f'\r[{bar}] {pct:.0f}% [{vid}] {speaker}: {text[:35]}...', end='', flush=True)

        try:
            proc = await asyncio.create_subprocess_exec(
                sys.executable, '-m', 'edge_tts',
                '--voice', voice, '--ssml', ssml, '--write-media', out,
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            await proc.communicate()
            if os.path.exists(out) and os.path.getsize(out) > 0:
                done += 1
            else:
                print(f'\n  ❌ {vid} 生成失败')
        except Exception as e:
            print(f'\n  ❌ {vid} 错误: {e}')

    print(f'\n\n✅ 完成! {done}/{total} 条配音已生成')
    print(f'📁 voice/ 文件夹中共 {done} 个 MP3 文件')

asyncio.run(gen_all())
