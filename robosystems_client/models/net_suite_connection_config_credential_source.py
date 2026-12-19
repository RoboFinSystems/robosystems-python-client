from enum import Enum


class NetSuiteConnectionConfigCredentialSource(str, Enum):
  ENV = "env"
  OAUTH = "oauth"

  def __str__(self) -> str:
    return str(self.value)
