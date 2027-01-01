import asyncio
import logging
import smtplib
from email.message import EmailMessage

log = logging.getLogger(__name__)


class ConsoleEmailSender:
    """For development: nothing leaves the machine."""

    async def send(self, to: str, subject: str, body: str) -> None:
        log.info("email not sent (console adapter): %s", subject)


class SmtpEmailSender:
    def __init__(self, host: str, port: int, username: str, password: str) -> None:
        self._host = host
        self._port = port
        self._username = username
        self._password = password

    async def send(self, to: str, subject: str, body: str) -> None:
        message = EmailMessage()
        message["From"] = self._username
        message["To"] = to
        message["Subject"] = subject
        message.set_content(body)
        await asyncio.to_thread(self._deliver, message)

    def _deliver(self, message: EmailMessage) -> None:
        with smtplib.SMTP(self._host, self._port, timeout=30) as server:
            server.starttls()
            server.login(self._username, self._password)
            server.send_message(message)
