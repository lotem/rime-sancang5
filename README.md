# 三碼倉頡輸入法

配方： ℞ **lotem/rime-sancang5**

[Rime](https://rime.im) 三碼倉頡輸入方案

## 三碼倉頡簡介

三碼倉頡，由 rime-cangjie 倉頡五代單字碼表推導。

原作爲朱邦復發明的倉頡輸入法。

### 取碼方法

每字取首、次、尾三碼

組合字分成字首、字身，取碼方法爲

  - 字首取首、尾二碼，字身取尾碼
  - 字首爲一碼盡取，字身取首、尾至多二碼

### 方案特點

本方案支持詞句連書、自動調整詞頻、記憶新詞

單碼字可綴以 `;` 或 `'` 鍵與後字的編碼隔開

以 <code>`</code> 鍵開始輸入拼音反查倉頡碼

## 安裝

[東風破](https://github.com/rime/plum) 安裝口令： `bash rime-install lotem/rime-sancang5`

### 安裝三碼倉頡·簡化字方案

```
bash rime-install lotem/rime-sancang5 essay-simp pinyin-simp
bash rime-install lotem/rime-octagram-data@hans lotem/rime-octagram-data
```

### 啓用輸入方案

``` yaml
patch:
  schema_list/+:
    - schema: sancang5
    - schema: sancang5_simp
```

授權條款：見 [LICENSE](LICENSE)
