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
  def readFile(cls, file: str, encoding: str = None) -> List[Message]:
    """
    Read LINE chat log file with improved encoding and parsing robustness.

    Args:
        file: Path to the LINE exported txt file
        encoding: Manually specify encoding (e.g. 'utf-8').
                  If None, will try multiple encodings (Japanese priority by default).

    Returns:
        List of Message objects
    """
    lines = []

    # Encoding strategy: respect original author (Japanese first), but support Thai
    if encoding:
      # User specified encoding
      with open(file, encoding=encoding, errors='replace') as f:
        lines = f.readlines()[2:]
    else:
      # Auto detection with Japanese priority (cp932 first)
      encodings = ['cp932', 'shift_jis', 'utf-8', 'utf-8-sig', 'gbk', 'euc-jp']
      for enc in encodings:
        try:
          with open(file, encoding=enc, errors='replace') as f:
            lines = f.readlines()[2:]
          break
        except UnicodeDecodeError:
          continue
        except Exception:
          continue

    # Final fallback
    if not lines:
      with open(file, encoding='utf-8', errors='replace') as f:
        lines = f.readlines()[2:]

    # ==================== Safer parsing logic ====================
    dateString = "2020/01/01"
    isNextNewDate = False
    messages: List[Message] = []

    for line in lines:
      line = line.rstrip('\n\r')

      if not line.strip():  # Empty line
        isNextNewDate = True
        continue

      # New date header
      if isNextNewDate and re.match(r'\d{4}/\d{2}/\d{2}', line):
        dateString = line[:10]
        isNextNewDate = False
        continue

      splitted = line.split('\t')

      # New message line
      if len(splitted) >= 3 and re.fullmatch(r'\d{2}:\d{2}', splitted[0]):
        try:
          time = datetime.strptime(f'{dateString} {splitted[0]}', '%Y/%m/%d %H:%M')
          msg = cls.makeMessafeFromLine(splitted, time)
          messages.append(msg)
        except Exception:
          continue  # Skip malformed lines

      # Continuation of previous message (multi-line)
      elif messages:
        messages[-1].addMessage(line.replace('"', ''))
      # Ignore lines before first message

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
