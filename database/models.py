import sqlite3
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, db_name: str = "deadlines.db"):
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS deadlines (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        subject TEXT NOT NULL,
                        date TEXT NOT NULL,
                        homework TEXT NOT NULL,
                        description TEXT,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_user_id ON deadlines (user_id)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_date ON deadlines (date)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_user_date ON deadlines (user_id, date)')
                
                conn.commit()
                logger.info("База данных инициализирована успешно")
                
        except sqlite3.Error as e:
            logger.error(f"Ошибка инициализации базы данных: {e}")
            raise
    
    def add_deadline(self, user_id: int, subject: str, date: str, homework: str, description: str = "") -> int:
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO deadlines (user_id, subject, date, homework, description)
                    VALUES (?, ?, ?, ?, ?)
                ''', (user_id, subject, date, homework, description))
                conn.commit()
                deadline_id = cursor.lastrowid
                logger.info(f"Дедлайн добавлен: {subject} для пользователя {user_id}")
                return deadline_id
        except sqlite3.Error as e:
            logger.error(f"Ошибка добавления дедлайна: {e}")
            return -1
    
    def get_user_deadlines(self, user_id: int) -> List[Dict]:
        try:
            with sqlite3.connect(self.db_name) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM deadlines WHERE user_id = ? ORDER BY date ASC, subject ASC', (user_id,))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Ошибка получения дедлайнов: {e}")
            return []
    
    def get_active_deadlines(self, user_id: int) -> List[Dict]:
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            with sqlite3.connect(self.db_name) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM deadlines WHERE user_id = ? AND date >= ? ORDER BY date ASC, subject ASC', (user_id, today))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Ошибка получения активных дедлайнов: {e}")
            return []
    
    def get_expired_deadlines(self, user_id: int) -> List[Dict]:
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            with sqlite3.connect(self.db_name) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM deadlines WHERE user_id = ? AND date < ? ORDER BY date DESC', (user_id, today))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Ошибка получения просроченных дедлайнов: {e}")
            return []
    
    def get_upcoming_deadlines(self, user_id: int, days: int = 7) -> List[Dict]:
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            future_date = (datetime.now() + timedelta(days=days)).strftime('%Y-%m-%d')
            with sqlite3.connect(self.db_name) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM deadlines WHERE user_id = ? AND date BETWEEN ? AND ? ORDER BY date ASC', (user_id, today, future_date))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Ошибка получения ближайших дедлайнов: {e}")
            return []
    
    def delete_deadline(self, deadline_id: int, user_id: int) -> bool:
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM deadlines WHERE id = ? AND user_id = ?', (deadline_id, user_id))
                conn.commit()
                deleted = cursor.rowcount > 0
                if deleted:
                    logger.info(f"Дедлайн {deadline_id} удален")
                return deleted
        except sqlite3.Error as e:
            logger.error(f"Ошибка удаления дедлайна: {e}")
            return False
    
    def delete_all_user_deadlines(self, user_id: int) -> int:
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM deadlines WHERE user_id = ?', (user_id,))
                conn.commit()
                deleted_count = cursor.rowcount
                logger.info(f"Удалено {deleted_count} дедлайнов пользователя {user_id}")
                return deleted_count
        except sqlite3.Error as e:
            logger.error(f"Ошибка удаления всех дедлайнов: {e}")
            return 0
    
    def cleanup_expired_deadlines(self, user_id: int) -> int:
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM deadlines WHERE user_id = ? AND date < ?', (user_id, today))
                conn.commit()
                deleted_count = cursor.rowcount
                if deleted_count > 0:
                    logger.info(f"Удалено {deleted_count} просроченных дедлайнов")
                return deleted_count
        except sqlite3.Error as e:
            logger.error(f"Ошибка очистки просроченных дедлайнов: {e}")
            return 0
    
    def get_deadline_by_id(self, deadline_id: int, user_id: int) -> Optional[Dict]:
        try:
            with sqlite3.connect(self.db_name) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM deadlines WHERE id = ? AND user_id = ?', (deadline_id, user_id))
                row = cursor.fetchone()
                return dict(row) if row else None
        except sqlite3.Error as e:
            logger.error(f"Ошибка получения дедлайна по ID: {e}")
            return None
    
    def update_deadline(self, deadline_id: int, user_id: int, **kwargs) -> bool:
        try:
            allowed_fields = {'subject', 'date', 'homework', 'description'}
            update_fields = {k: v for k, v in kwargs.items() if k in allowed_fields}
            
            if not update_fields:
                return False
            
            set_clause = ', '.join([f"{field} = ?" for field in update_fields.keys()])
            values = list(update_fields.values())
            values.extend([deadline_id, user_id])
            
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute(f'UPDATE deadlines SET {set_clause} WHERE id = ? AND user_id = ?', values)
                conn.commit()
                updated = cursor.rowcount > 0
                if updated:
                    logger.info(f"Дедлайн {deadline_id} обновлен")
                return updated
        except sqlite3.Error as e:
            logger.error(f"Ошибка обновления дедлайна: {e}")
            return False
    
    def get_user_stats(self, user_id: int) -> Dict:
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                
                cursor.execute('SELECT COUNT(*) FROM deadlines WHERE user_id = ?', (user_id,))
                total = cursor.fetchone()[0]
                
                cursor.execute('SELECT COUNT(*) FROM deadlines WHERE user_id = ? AND date >= ?', (user_id, today))
                active = cursor.fetchone()[0]
                
                cursor.execute('SELECT COUNT(*) FROM deadlines WHERE user_id = ? AND date < ?', (user_id, today))
                expired = cursor.fetchone()[0]
                
                cursor.execute('SELECT subject, date, homework FROM deadlines WHERE user_id = ? AND date >= ? ORDER BY date ASC LIMIT 1', (user_id, today))
                nearest = cursor.fetchone()
                
                cursor.execute('SELECT subject, COUNT(*) as count FROM deadlines WHERE user_id = ? GROUP BY subject ORDER BY count DESC LIMIT 1', (user_id,))
                popular_subject = cursor.fetchone()
                
                stats = {
                    'total': total,
                    'active': active,
                    'expired': expired,
                    'nearest_deadline': {
                        'subject': nearest[0] if nearest else None,
                        'date': nearest[1] if nearest else None,
                        'homework': nearest[2] if nearest else None
                    } if nearest else None,
                    'popular_subject': {
                        'subject': popular_subject[0] if popular_subject else None,
                        'count': popular_subject[1] if popular_subject else 0
                    } if popular_subject else None
                }
                
                return stats
        except sqlite3.Error as e:
            logger.error(f"Ошибка получения статистики: {e}")
            return {}
    
    def search_deadlines(self, user_id: int, search_term: str) -> List[Dict]:
        try:
            search_pattern = f'%{search_term}%'
            with sqlite3.connect(self.db_name) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM deadlines WHERE user_id = ? AND (subject LIKE ? OR homework LIKE ? OR description LIKE ?) ORDER BY date ASC', 
                             (user_id, search_pattern, search_pattern, search_pattern))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Ошибка поиска дедлайнов: {e}")
            return []
    
    def get_deadlines_by_subject(self, user_id: int, subject: str) -> List[Dict]:
        try:
            with sqlite3.connect(self.db_name) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM deadlines WHERE user_id = ? AND subject = ? ORDER BY date ASC', (user_id, subject))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Ошибка получения дедлайнов по предмету: {e}")
            return []

db = Database()
