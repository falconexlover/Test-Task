#!/usr/bin/env python3
"""
Интеграционный тест для проверки структуры проекта и ключевых файлов
"""
import os
import unittest
from pathlib import Path


class TestProjectStructure(unittest.TestCase):
    """Тесты для проверки структуры проекта"""
    
    def setUp(self):
        """Настройка тестов"""
        self.project_root = Path(__file__).parent.parent.parent
        self.src_dir = self.project_root / "alkoteka_parser"
    
    def test_main_directories_exist(self):
        """Тест наличия основных директорий"""
        expected_dirs = [
            self.src_dir,
            self.project_root / "tests",
            self.project_root / "tests" / "unit", 
            self.project_root / "tests" / "integration",
            self.project_root / "tests" / "data"
        ]
        
        for directory in expected_dirs:
            with self.subTest(directory=directory):
                self.assertTrue(directory.exists(), f"Директория {directory} не существует")
    
    def test_main_files_exist(self):
        """Тест наличия основных файлов"""
        expected_files = [
            self.src_dir / "spiders" / "alkoteka.py",
            self.src_dir / "items.py",
            self.src_dir / "middlewares.py",
            self.src_dir / "settings.py",
            self.project_root / "scrapy.cfg",
            self.project_root / "README.md",
            self.project_root / "requirements.txt"
        ]
        
        for file_path in expected_files:
            with self.subTest(file=file_path):
                self.assertTrue(file_path.exists(), f"Файл {file_path} не существует")
                
    def test_test_files_exist(self):
        """Тест наличия тестовых файлов"""
        expected_test_files = [
            self.project_root / "tests" / "unit" / "test_spider_unit.py",
            self.project_root / "tests" / "integration" / "test_format.py"
        ]
        
        for file_path in expected_test_files:
            with self.subTest(file=file_path):
                self.assertTrue(file_path.exists(), f"Тестовый файл {file_path} не существует")


if __name__ == '__main__':
    unittest.main()