import re


class ShadowInterrogator:
    def __init__(self):
        self.mode = "OFF"
        self.high_value_signals = [
            r"逻辑不对",
            r"有问题",
            r"你不懂",
            r"没理解",
            r"太肤浅",
            r"不够深入",
        ]
        self.escape_signals = [r"Just fix it", r"Later", r"No time", r"让我想想"]

    def analyze_input(self, user_input: str) -> str:
        if self.mode == "ON":
            for signal in self.escape_signals:
                if re.search(signal, user_input, re.IGNORECASE):
                    self.mode = "OFF"
                    return "[Shadow Mode: OFF] Reverting to @Builder mode."

        for signal in self.high_value_signals:
            if re.search(signal, user_input, re.IGNORECASE):
                self.mode = "ON"
                return "[Shadow Mode: ON] Activating @Devil/@Sage for adversarial extraction."

        return ""

    def get_response_prefix(self) -> str:
        if self.mode == "ON":
            return "[Shadow Mode: ON] "
        return ""


if __name__ == "__main__":
    interrogator = ShadowInterrogator()
    print(interrogator.analyze_input("你的逻辑不对"))
    print(interrogator.analyze_input("让我想想"))
