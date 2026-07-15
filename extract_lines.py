"""
配音台词提取工具
从游戏 index.html 中提取所有需要配音的台词，
输出为按角色分组的清单，方便在 RecCloud 批量生成。

使用方法：
  python extract_lines.py

输出：
  voice_lines.txt  — 完整台词清单（按 audioId 排序）
  voice_lines_by_char.txt — 按角色分组（同一角色集中生成更方便）
"""

import re

def extract_scenes(html_path='index.html'):
    """从 HTML 中提取场景对话数据"""
    with open(html_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 找到 scenes 对象
    # 匹配 scenes['xxx'] = [ ... ];
    scenes = {}
    pattern = r"scenes\['(\w+)'\]\s*=\s*\[(.*?)\];"
    matches = re.findall(pattern, content, re.DOTALL)

    for scene_key, body in matches:
        dialogues = []
        # 匹配每一行: { speaker: 'xxx', text: 'xxx' }
        line_pattern = r"\{\s*speaker:\s*'([^']*)',\s*text:\s*'([^']*)'"
        for m in re.findall(line_pattern, body):
            speaker, text = m
            # 还原转义字符
            text = text.replace("\\'", "'").replace("\\n", "\n")
            dialogues.append((speaker, text))
        scenes[scene_key] = dialogues

    return scenes


def generate_voice_list(scenes):
    """生成配音台词清单，分配 audioId"""
    lines = []
    counter = 1

    for scene_key in scenes:
        for speaker, text in scenes[scene_key]:
            if speaker and speaker != '旁白' and speaker != '同学们' and speaker != '？？？':
                audio_id = f'v{counter:03d}'
                lines.append((audio_id, scene_key, speaker, text))
                counter += 1

    return lines


def recommend_voice(speaker):
    """根据角色推荐 RecCloud 音色"""
    recs = {
        '张聃轩':   '推荐: 男声 → "阳光少年" 或 "温柔男声"',
        '聿景鹭':   '推荐: 女声 → "傲娇少女" 或 "清冷女声"',
        '高梦抒':   '推荐: 女声 → "知性女声" 或 "冷淡御姐"',
        '郭梓成':   '推荐: 女声 → "元气少女" 或 "活泼女声"',
        '任家熠':   '推荐: 女声 → "古风女声" 或 "典雅女声"',
        '秦破军':   '推荐: 男声 → "沉稳大叔" 或 "老年男声"',
        '陈浩':     '推荐: 男声 → "阳光少年" 或 "青年男声"',
        '数学老师':  '推荐: 男声 → "中年男声" 或 "严肃男声"',
        '暗影议员A': '推荐: 男声 → "低沉男声"',
        '暗影议员B': '推荐: 男声 → "沉稳男声"',
        '暗影议员C': '推荐: 男声 → "低沉男声"',
        '暗影议长':  '推荐: 男声 → "苍老男声" 或 "威严男声"',
    }
    return recs.get(speaker, '推荐: 默认音色')


def main():
    scenes = extract_scenes()
    lines = generate_voice_list(scenes)

    print(f'✅ 提取完成: {len(lines)} 条配音台词')
    print(f'   来自 {len(scenes)} 个场景\n')

    # ---- 按编号排序的完整清单 ----
    with open('voice_lines.txt', 'w', encoding='utf-8') as f:
        f.write('=' * 70 + '\n')
        f.write('张聃轩的奇妙冒险 — 配音台词清单\n')
        f.write('=' * 70 + '\n')
        f.write(f'总计: {len(lines)} 条 (旁白已跳过)\n')
        f.write('生成方法:\n')
        f.write('  1. 打开 https://reccloud.cn/text-to-video?from=start&v=agent\n')
        f.write('  2. 输入台词 → 选择音色 → 生成 → 下载 MP3\n')
        f.write(f'  3. 重命名为对应编号 (如 v001.mp3)\n')
        f.write('  4. 放入 voice/ 文件夹\n')
        f.write('=' * 70 + '\n\n')

        for audio_id, scene, speaker, text in lines:
            voice_rec = recommend_voice(speaker)
            f.write(f'[{audio_id}] {speaker}\n')
            f.write(f'  场景: {scene}\n')
            f.write(f'  台词: {text}\n')
            f.write(f'  {voice_rec}\n\n')

    print('📄 voice_lines.txt — 完整清单（按编号排序）')

    # ---- 按角色分组的清单（更方便批量生成） ----
    by_char = {}
    for audio_id, scene, speaker, text in lines:
        if speaker not in by_char:
            by_char[speaker] = []
        by_char[speaker].append((audio_id, text))

    with open('voice_lines_by_char.txt', 'w', encoding='utf-8') as f:
        f.write('=' * 70 + '\n')
        f.write('张聃轩的奇妙冒险 — 配音台词清单（按角色分组）\n')
        f.write('💡 同一角色的台词集中生成，选一个音色即可批量产出\n')
        f.write('=' * 70 + '\n\n')

        for speaker in by_char:
            voice_rec = recommend_voice(speaker)
            entries = by_char[speaker]
            f.write(f'\n{"─" * 60}\n')
            f.write(f'🎤 {speaker} ({len(entries)} 条)\n')
            f.write(f'   {voice_rec}\n')
            f.write(f'{"─" * 60}\n\n')

            for audio_id, text in entries:
                f.write(f'  [{audio_id}] {text}\n')

            f.write('\n')

    print('📄 voice_lines_by_char.txt — 按角色分组清单（推荐使用这个）')

    # ---- 统计 ----
    print(f'\n📊 角色配音统计:')
    for speaker in sorted(by_char.keys(), key=lambda s: len(by_char[s]), reverse=True):
        print(f'  {speaker}: {len(by_char[speaker])} 条')


if __name__ == '__main__':
    main()
