import threading
from typing import Dict, List, Optional
from app.models.application import Application


class ApplicationRepository:
    _instance: Optional["ApplicationRepository"] = None
    _class_lock = threading.Lock()

    def __new__(cls) -> "ApplicationRepository":
        if cls._instance is None:
            with cls._class_lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._store: Dict[str, Dict[str, Application]] = {}
                    instance._lock = threading.Lock()
                    cls._instance = instance
        return cls._instance

    def create(self, user_id: str, application: Application) -> Application:
        with self._lock:
            if user_id not in self._store:
                self._store[user_id] = {}
            self._store[user_id][application.application_id] = application
            return application

    def get(self, user_id: str, application_id: str) -> Optional[Application]:
        return self._store.get(user_id, {}).get(application_id)

    def update(self, user_id: str, application: Application) -> Optional[Application]:
        with self._lock:
            user_applications = self._store.get(user_id, {})
            if application.application_id not in user_applications:
                return None
            self._store[user_id][application.application_id] = application
            return application

    def list_by_user(self, user_id: str) -> List[Application]:
        return list(self._store.get(user_id, {}).values())
