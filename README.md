# Automated Supplier Price List Processor

**English** | [Русский](#Русский)

## Description

A Python automation service that monitors a dedicated email inbox for price lists from wholesale suppliers, processes the attached Excel files, and generates standardized XML feeds for automatic import into the client's e-commerce website. Running autonomously on a Linux server, it eliminates manual data handling and ensures the online product catalog is always up-to-date.

## Key Functionalities

*   **Email Monitoring:** Continuously scans a designated email account for incoming messages from authorized suppliers.
*   **Smart Attachment Processing:** Identifies and downloads relevant XLSX price list files based on sender identity and file name patterns.
*   **Multi-Format Data Parsing:** Extracts and transforms product data from three different supplier-specific Excel formats into a unified structure.
*   **XML Feed Generation:** Creates standardized XML files ready for bulk upload to the e-commerce platform.
*   **Scheduled Reporting:** Sends daily Telegram reports to managers confirming email processing status, successful data retrieval, and any operational errors.

## Tech Stack

*   Python
*   IMAP library (imaplib)
*   OpenPyXL (for Excel processing)
*   XML (lxml/ElementTree)
*   Telegram Bot API

## Project Context & Development Notes

Developed in 2024, this system replaced a completely manual process where managers had to regularly check email, download attachments, reformat data in Excel, and manually upload it to the website - a time-consuming and error-prone workflow.

The solution was built incrementally:
1.  Initially deployed to handle a single supplier's specific price list format.
2.  Successfully extended to support two additional suppliers with different file structures, demonstrating the system's scalable architecture.
3.  Each supplier integration required developing custom parsers while maintaining a consistent output format (XML).

The daily Telegram summary provides crucial operational visibility without overwhelming the team with notifications, embodying the "set and forget" principle while maintaining accountability.

## Why It's Here

This repository showcases my ability to:

*   Automate complex, multi-step business processes involving external data sources.
*   Create flexible systems that can adapt to and parse multiple data formats from different partners.
*   Build reliable integrations across diverse platforms (email → file processing → e-commerce).
*   Develop "invisible" automation that works continuously in the background with minimal human intervention.
*   Provide clear operational reporting that gives stakeholders confidence in the automated process.

---

# Русский

## Описание

Сервис автоматизации на Python, который мониторит выделенную почтовую папку на наличие прайс-листов от оптовых поставщиков, обрабатывает прикрепленные Excel-файлы и генерирует стандартизированные XML-фиды для автоматической загрузки на сайт интернет-магазина клиента. Работая автономно на Linux-сервере, он устраняет ручную обработку данных и гарантирует, что онлайн-каталог товаров всегда актуален.

## Ключевые функции

*   **Мониторинг почты:** Постоянно проверяет указанную почтовую папку на входящие сообщения от авторизованных поставщиков.
*   **Интеллектуальная обработка вложений:** Определяет и загружает соответствующие XLSX-файлы прайс-листов на основе идентификатора отправителя и шаблонов имени файла.
*   **Парсинг данных в multiple форматах:** Извлекает и преобразует данные о товарах из трех различных эксель-форматов от разных поставщиков в унифицированную структуру.
*   **Генерация XML-фида:** Создает стандартизированные XML-файлы, готовые для массовой загрузки на платформу электронной коммерции.
*   **Плановые отчеты:** Отправляет ежедневные отчеты в Telegram менеджерам, подтверждающие статус обработки почты, успешное получение данных и любые операционные ошибки.

## Стек технологий

*   Python
*   IMAP библиотека (imaplib)
*   OpenPyXL (для обработки Excel)
*   XML (lxml/ElementTree)
*   Telegram Bot API

## Контекст проекта и заметки о разработке

Разработанная в 2024 году, эта система заменила полностью ручной процесс, при котором менеджеры должны были регулярно проверять почту, скачивать вложения, переформатировать данные в Excel и вручную загружать их на сайт — трудоемкий и подверженный ошибкам процесс.

Решение строилось инкрементально:
1.  Изначально развернуто для обработки специфического формата прайс-листа одного поставщика.
2.  Успешно расширено для поддержки двух дополнительных поставщиков с различными структурами файлов, что продемонстрировало масштабируемость архитектуры.
3.  Каждая интеграция поставщика требовала разработки кастомных парсеров при сохранении согласованного выходного формата (XML).

Ежедневная Telegram-сводка обеспечивает важную операционную видимость без перегрузки команды уведомлениями, воплощая принцип "установил и забыл", сохраняя при этом подотчетность.

## Почему этот проект здесь

Этот репозиторий демонстрирует мои способности:

*   Автоматизировать сложные, многошаговые бизнес-процессы с участием внешних источников данных.
*   Создавать гибкие системы, которые могут адаптироваться и парсить multiple форматы данных от разных партнеров.
*   Строить надежные интеграции между разнородными платформами (почта → обработка файлов → e-commerce).
*   Разрабатывать "невидимую" автоматизацию, которая работает непрерывно в фоновом режиме с минимальным вмешательством человека.
*   Обеспечивать четкое оперативное отчетность, которая дает стейкхолдерам уверенность в автоматизированном процессе.