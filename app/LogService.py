
import logging

class LogService:
    def __init__(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('cpm_tungtt.log'),
                logging.StreamHandler()
            ]
        )
    
    @staticmethod
    def log_info(message):
        logging.info(f'[INFO] {message}')

    @staticmethod
    def log_error(message):
        logging.error(f'[ERROR] {message}')