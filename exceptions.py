class ParserException(Exception):

    def __init__(self, message, line):
        self.line = line
        self.message = message
        super().__init__(f"(Line {line+1}) {message}")
    
class EncoderException(Exception):

    def __init__(self, message, line):
        self.line = line
        self.message = message
        super().__init__(f"{message} (Line {line+1})")

class AssemblerException(Exception):

    def __init__(self, message):
        self.message = message
        super().__init__(message)


    