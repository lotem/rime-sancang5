# -*- coding: utf-8 -*-
import os
import sys

def extract_three_code(stem_str):
    """
    動態穿透演算法：根據包含結構的層級，精準提取首、次、外圍尾碼。
    """
    pure_code = stem_str.replace("'", "")
    if len(pure_code) <= 3:
        return pure_code

    layers = stem_str.split("'")
    code1 = pure_code[0]  # 第一碼永遠是絕對首碼
    code2 = pure_code[1]  # 第二碼永遠是絕對次碼

    # 根據拓撲層級的長度，動態判定宏觀外部尾碼 (tail_code)
    if len(layers[0]) >= 3:
        tail_code = layers[0][-1]
    elif len(layers[0]) == 2:
        tail_code = layers[1][-1] if len(layers) > 1 else pure_code[-1]
    else:
        if len(layers) > 1 and len(layers[1]) >= 2:
            tail_code = layers[1][-1]
        elif len(layers) > 2:
            tail_code = layers[2][-1]
        else:
            tail_code = pure_code[-1]

    return code1 + code2 + tail_code


def load_stems(stem_dict_path):
    """
    載入特徵表，建立雙重對齊索引與單字容錯索引。
    """
    stems_by_key = {}
    stems_by_hanzi = {}

    if not os.path.exists(stem_dict_path):
        print(f"錯誤：找不到構詞特徵表 {stem_dict_path}", file=sys.stderr)
        return {}, {}

    in_data_zone = False
    with open(stem_dict_path, 'r', encoding='utf-8') as f:
        for line in f:
            stripped = line.strip()
            if stripped == '...':
                in_data_zone = True
                continue
            if not in_data_zone:
                continue
            if not stripped or stripped.startswith('#'):
                continue

            parts = stripped.split('\t')
            if len(parts) >= 2:
                hanzi = parts[0]
                code = parts[1]
                stem_code = parts[2] if len(parts) >= 3 else parts[1]

                stems_by_key[(hanzi, code)] = stem_code
                if hanzi not in stems_by_hanzi:
                    stems_by_hanzi[hanzi] = stem_code

    return stems_by_key, stems_by_hanzi


def merge_and_convert(master_path, stem_path, output_path):
    print("正在讀取構詞特徵表...")
    stems_by_key, stems_by_hanzi = load_stems(stem_path)
    print(f"成功載入 {len(stems_by_key)} 組精準字形結構特徵。")

    if not os.path.exists(master_path):
        print(f"錯誤：找不到主字典檔 {master_path}", file=sys.stderr)
        return

    output_lines = []
    in_data_zone = False
    converted_count = 0
    bypass_count = 0        # 觸發長度保護的字數（<=3碼）
    stem_hit_count = 0      # 成功套用包含結構（有'）的字數
    standard_trunc_count = 0 # 進行標準截斷的字數（無'或無特徵碼）

    with open(master_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not in_data_zone:
                if line.startswith('name:'):
                    output_lines.append('name: "sancang5"\n')
                elif line.strip() == '...':
                    in_data_zone = True
                    output_lines.append(line)
                else:
                    output_lines.append(line)
                continue

            stripped = line.strip()
            if not stripped or stripped.startswith('#'):
                output_lines.append(line)
                continue

            parts = stripped.split('\t')
            if len(parts) < 2:
                output_lines.append(line)
                continue

            hanzi = parts[0]
            original_code = parts[1]
            other_parts = parts[2:]

            # 1. 第一道防線：長度保護機制（<= 3 碼直接放行，保護「士、七、乙、入、囗」等字根單字）
            if len(original_code) <= 3:
                three_code = original_code
                bypass_count += 1
            else:
                # 2. 尋找推導特徵碼
                stem_code = None
                if (hanzi, original_code) in stems_by_key:
                    stem_code = stems_by_key[(hanzi, original_code)]
                elif hanzi in stems_by_hanzi:
                    stem_clean = stems_by_hanzi[hanzi].replace("'", "")
                    if len(original_code) == len(stem_clean):
                        stem_code = stems_by_hanzi[hanzi]

                # 3. 核心決策：只對含有 "'" 的特徵碼進行幾何分析
                if stem_code and "'" in stem_code:
                    three_code = extract_three_code(stem_code)
                    stem_hit_count += 1
                else:
                    # 輔助字形字（不含'）或無特徵碼普通字，直接進行標準首、次、尾截斷，安全防止字根塌陷
                    three_code = original_code[0] + original_code[1] + original_code[-1]
                    standard_trunc_count += 1

            converted_count += 1
            new_parts = [hanzi, three_code] + other_parts
            output_lines.append('\t'.join(new_parts) + '\n')

    with open(output_path, 'w', encoding='utf-8') as f:
        f.writelines(output_lines)

    print(f"\n🎉 轉換與合併順利完成！")
    print(f"----------------------------------------")
    print(f" - 主字典總計處理字行：{converted_count} 行")
    print(f" - 觸發長度保護（直接保留）：{bypass_count} 行")
    print(f" - 成功套用包含結構（有 '）：{stem_hit_count} 行")
    print(f" - 執行標準截斷（無 '）：{standard_trunc_count} 行")
    print(f" - 已產出全新五代三碼字典：{output_path}")


if __name__ == '__main__':
    merge_and_convert(
        master_path='cangjie5.dict.yaml',
        stem_path='cangjie5.stem.dict.yaml',
        output_path='sancang5.dict.yaml'
    )
