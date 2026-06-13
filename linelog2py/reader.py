# Author: Yuji Sasaki <yuji@sasaki.dev>
# Copyright (c) 2022 Yuji Sasaki
# License: MIT License

from datetime import datetime
from itertools import groupby
import re
from typing import List

from .message import Message
from .category import Category

class Reader:
  @classmethod
  def readFile(cls, file: str) -> List[Message]:
    lines = []

    # Improved encoding compatibility (respect original + support Thai)
    encodings = ['cp932', 'shift_jis', 'utf-8', 'utf-8-sig', 'gbk', 'euc-jp']

    for encoding in encodings:
      try:
        with open(file, encoding=encoding, errors='replace') as f:
          lines = f.readlines()[2:]
        break
      except UnicodeDecodeError:
        continue
      except Exception:
        continue

    # Fallback
    if not lines:
      with open(file, encoding='utf-8', errors='replace') as f:
        lines = f.readlines()[2:]

    # ==================== Safer parsing logic ====================
    dateString = "2020/01/01"
    isNextNewDate = False
    messages: List[Message] = []

    for line in lines:
      line = line.rstrip('\n')  # 清理换行

      if not line.strip():  # 空行
        isNextNewDate = True
        continue

      if isNextNewDate and re.match(r'\d{4}/\d{2}/\d{2}', line):
        dateString = line[:10]
        isNextNewDate = False
        continue

      splitted = line.split('\t')

      # 如果是正常的新消息行
      if len(splitted) >= 3 and re.fullmatch(r'\d{2}:\d{2}', splitted[0]):
        time_str = f'{dateString} {splitted[0]}'
        try:
          time = datetime.strptime(time_str, '%Y/%m/%d %H:%M')
        except ValueError:
          continue  # 日期解析失败就跳过

        msg = cls.makeMessafeFromLine(splitted, time)
        messages.append(msg)

      # 否则是多行消息的延续
      elif messages:  # ← 关键修复：必须先有消息才能追加
        messages[-1].addMessage(line.replace('"', ''))
      # else: 忽略开头不规则的行

    return messages

  @classmethod
  def makeMessafeFromLine(cls, lineSplitted: List[str], time: str) -> Message:
    text = "".join(lineSplitted[2:]).replace('"','').replace('\n', '')
    if text.startswith("[") and text.endswith("]"):
      return Message(time, lineSplitted[1], text, Category.fromLabel(text))
    else:
      if text.startswith("[Poll]"):
        return Message(time, lineSplitted[1], text, Category.POLL)
      if text.startswith("☎ 通話時間") or text.startswith("☎ Call time"):
        return Message(time, lineSplitted[1], text, Category.CALL)
      elif text.startswith("☎ 通話をキャンセルしました") or text.startswith("☎ Canceled call"):
        return Message(time, lineSplitted[1], text, Category.CALL_CANCELLED)
      elif text.startswith("☎ 不在着信") or text.startswith("☎ No answer"):
        return Message(time, lineSplitted[1], text, Category.CALL_MISSED)
      elif lineSplitted[1] == "" and (text.endswith("unsent a message.") or text.endswith("メッセージの送信を取り消しました")):
        return Message(time, lineSplitted[1], text, Category.UNSENT)
      else:
        return Message(time, lineSplitted[1], text)
