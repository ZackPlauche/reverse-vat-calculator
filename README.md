# Reverse VAT Calculator

A simple Python application with a Tkinter GUI for calculating reverse VAT (Value Added Tax). Enter an amount that includes VAT, and the calculator instantly shows you what the original amount was before VAT was added.

## Features

- **Instant calculation** - No submit button needed, calculations update as you type
- **Multi-currency support** - Calculate with USD or EUR
- **Live exchange rates** - Automatically fetches current USD to EUR exchange rates from the European Central Bank (ECB)
- **Real-time conversion** - Converts USD to EUR and shows all amounts in EUR
- **Clean interface** - Simple, easy-to-use Tkinter GUI

## Requirements

- Python 3.8 or higher
- [UV](https://github.com/astral-sh/uv) (Python package manager)

## Installation

1. Clone or download this repository
2. Install dependencies using UV:

```bash
uv sync
```

Or simply run the script directly (UV will install dependencies automatically):

```bash
uv run reverse_vat_calculator.py
```

## Usage

1. Launch the application
2. Select your currency (USD or EUR) from the dropdown
3. Enter the amount that includes VAT in the input field
4. The calculator instantly shows:
   - **Amount in EUR** (when USD is selected, shows the converted amount)
   - **Amount before VAT** (the original amount without VAT)
   - **VAT amount (23%)** (how much VAT was included)

## How It Works

The reverse VAT calculation uses the formula:
- **Base Amount = Amount with VAT ÷ 1.23**

For example, if you enter €123.00:
- Base amount: €100.00 (123 ÷ 1.23)
- VAT amount: €23.00 (123 - 100)

When USD is selected, the amount is first converted to EUR using the current exchange rate from the ECB, then the reverse VAT calculation is performed.

## Exchange Rate Source

The application uses the **European Central Bank (ECB)** API to fetch daily USD to EUR exchange rates. This provides official, reliable exchange rate data similar to what financial institutions use.

## License

This project is open source and available for personal use.

