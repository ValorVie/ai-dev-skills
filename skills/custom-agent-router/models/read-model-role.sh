#!/usr/bin/env bash
# 用途：讀同目錄 models.conf 的一個角色，照 DISPATCH_MODE 依序輸出模型、推理強度各一行。
# 用法：bash docs/agents/read-model-role.sh <角色> <claude|codex>            第二個是「主控是哪一家」
#       bash docs/agents/read-model-role.sh <角色> --vendor <claude|codex>   指定要哪一家的模型
#       bash docs/agents/read-model-role.sh <[shared] 的角色>                可以不寫是哪一家
# 回答規則：
#   [by-role]、[own-vendor] 的角色一定要寫哪一家，兩種模式的命令一樣。
#     own-vendor：回 [own-vendor] 那一家的欄。by-role：回 [by-role] 那一列。
#     by-role 加 --vendor：[by-role] 那一列是那一家的模型（claude-／gpt- 開頭）就回它，不是就回 [own-vendor] 那一家的欄。
#   [shared] 的角色：兩種模式都回那一列。加 --vendor 而那一列不是那一家的模型就停。
# 格式：# 之後是註解，空白與 tab 分欄。第一個 [區塊] 之前只有一列 DISPATCH_MODE <by-role|own-vendor>；
#       [by-role] 角色、模型、強度；[own-vendor] 角色、Claude 模型、強度、Codex 模型、強度；
#       [shared] 角色、模型、強度；[analysis] key、路徑（這裡只檢查欄數）。角色清單就是檔案內容。
# 相依 Bash 3.2 以上。只讀檔，不 source、不寫入，無須回復。
# 缺檔、格式不合（整份檢查完才回答）、沒有這個角色、參數不對：回傳 2，標準輸出空白，標準錯誤寫哪一列、什麼問題。
set -euo pipefail
die() { printf '%s\n' "$*" >&2; exit 2; }
usage='用法：read-model-role.sh <角色> [claude|codex | --vendor <claude|codex>]'
vendor=''
case $# in
  1) role=$1 family='' ;;
  2) role=$1 family=$2 ;;
  3) [[ $2 == --vendor ]] || die "$usage"
     role=$1 family=$3 vendor=1 ;;
  *) die "$usage" ;;
esac
[[ $# == 1 || $family == claude || $family == codex ]] || die "只能是 claude 或 codex：$family"
config=$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/models.conf
[[ -f $config && -r $config ]] || die "角色設定無法讀取：$config"
value_pattern='^[a-zA-Z0-9][a-zA-Z0-9._-]*$'
number=0 mode='' section='' sections=' '
keys=() rows=() lines=() # 同一個索引是同一列；keys 是「區塊/角色」，順序同檔案
lookup() { # <區塊/角色>：found 設成它的索引，沒有就是空字串
  local i
  found=''
  for ((i = 0; i < ${#keys[@]}; i++)); do
    [[ ${keys[i]} != "$1" ]] || { found=$i; return 0; }
  done
}
while IFS= read -r line || [[ -n $line ]]; do
  number=$((number + 1))
  line=${line%$'\r'}
  read -r -a fields <<<"${line%%#*}"
  ((${#fields[@]})) || continue
  key=${fields[0]} at="models.conf 第 $number 列"
  if [[ $key == \[* ]]; then
    case ${fields[*]} in
      '[by-role]' | '[own-vendor]' | '[shared]' | '[analysis]') section=${key:1:${#key}-2} ;;
      *) die "${at}是不認得的區塊：$line" ;;
    esac
    [[ $sections != *" $section "* ]] || die "${at}的區塊重複：[$section]"
    sections+="$section "
    continue
  fi
  if [[ $key == DISPATCH_MODE ]]; then
    [[ -z $mode ]] || die "${at}的 DISPATCH_MODE 重複"
    [[ -z $section ]] || die "${at}的 DISPATCH_MODE 要放在第一個 […] 之前"
    ((${#fields[@]} == 2)) || die "${at}要是 2 欄，實際 ${#fields[@]} 欄：$line"
    [[ ${fields[1]} == by-role || ${fields[1]} == own-vendor ]] || die "${at}的 DISPATCH_MODE 只能是 by-role 或 own-vendor：${fields[1]}"
    mode=${fields[1]}
    continue
  fi
  case $section in
    by-role | shared) width=3 ;;
    own-vendor) width=5 ;;
    analysis) width=2 ;;
    *) die "${at}在第一個 […] 之前，那裡只能有 DISPATCH_MODE：$line" ;;
  esac
  ((${#fields[@]} == width)) || die "${at}在 [$section]，要是 $width 欄，實際 ${#fields[@]} 欄：$line"
  [[ $section != analysis ]] || continue
  for value in "${fields[@]:1}"; do
    [[ $value =~ $value_pattern ]] || die "${at}的值格式錯誤：$value"
  done
  entry=$section/$key
  lookup "$entry"
  [[ -z $found ]] || die "${at}的角色重複：$key"
  if [[ $section == own-vendor ]]; then
    [[ ${fields[1]} == claude-* ]] || die "${at}的角色 $key 左欄不是 Claude 模型：${fields[1]}"
    [[ ${fields[3]} == gpt-* ]] || die "${at}的角色 $key 右欄不是 Codex 模型：${fields[3]}"
  fi
  keys+=("$entry") rows+=("${fields[*]:1}") lines+=("$number")
done <"$config"
[[ -n $mode ]] || die 'models.conf 沒有 DISPATCH_MODE'
for section in by-role own-vendor shared analysis; do
  [[ $sections == *" $section "* ]] || die "models.conf 少了區塊 [$section]"
done
listed=''
for ((i = 0; i < ${#keys[@]}; i++)); do
  entry=${keys[i]}
  section=${entry%%/*} name=${entry#*/} at="models.conf 第 ${lines[i]} 列的角色 $name"
  case $section in
    by-role) lookup "own-vendor/$name"; [[ -n $found ]] || die "${at} 在 [by-role]，[own-vendor] 沒有" ;;
    own-vendor) lookup "by-role/$name"; [[ -n $found ]] || die "${at} 在 [own-vendor]，[by-role] 沒有" ;;
    shared)
      for other in by-role own-vendor; do
        lookup "$other/$name"
        [[ -z $found ]] || die "${at} 在 [shared]，也出現在另外兩塊"
      done ;;
  esac
  [[ $section == own-vendor ]] || listed+=" $name"
done
prefix=claude-
[[ $family != codex ]] || prefix=gpt-
lookup "shared/$role"
shared=$found
lookup "by-role/$role"
if [[ -n $shared ]]; then
  read -r -a row <<<"${rows[shared]}"
  [[ -z $vendor || ${row[0]} == "$prefix"* ]] ||
    die "models.conf 第 ${lines[shared]} 列的角色 $role 不是 $family 的模型：${row[0]}"
elif [[ -n $found ]]; then
  [[ -n $family ]] || die "角色 $role 要加 claude 或 codex"
  read -r -a row <<<"${rows[found]}"
  if [[ $mode == own-vendor || (-n $vendor && ${row[0]} != "$prefix"*) ]]; then
    lookup "own-vendor/$role"
    read -r -a row <<<"${rows[found]}"
    [[ $family == claude ]] || row=("${row[@]:2}")
  fi
else
  die "models.conf 沒有角色 ${role}。有的角色：${listed# }"
fi
printf '%s\n' "${row[0]}" "${row[1]}"
