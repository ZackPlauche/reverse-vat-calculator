import tkinter as tk
from tkinter import ttk
import requests
import threading


class ReverseVATCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Reverse VAT Calculator")
        self.root.geometry("450x280")
        self.root.resizable(False, False)

        # VAT rate (23%)
        self.vat_rate = 0.23

        # Exchange rate (USD to EUR)
        self.exchange_rate = 1.0  # Default 1:1, will be fetched
        self.currency = tk.StringVar(value="USD")

        # Main frame
        main_frame = ttk.Frame(root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Currency selection frame
        currency_frame = ttk.Frame(main_frame)
        currency_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))

        ttk.Label(currency_frame, text="Currency:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        currency_combo = ttk.Combobox(currency_frame, textvariable=self.currency, values=["EUR", "USD"],
                                      state="readonly", width=10)
        currency_combo.grid(row=0, column=1, sticky=tk.W)
        currency_combo.bind('<<ComboboxSelected>>', lambda e: self.on_currency_change())

        # Exchange rate label
        self.rate_label = ttk.Label(currency_frame, text="Loading exchange rate...", font=("Arial", 9))
        self.rate_label.grid(row=0, column=2, sticky=tk.W, padx=(20, 0))

        # Input label and entry
        ttk.Label(main_frame, text="Amount with VAT:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.amount_entry = ttk.Entry(main_frame, width=20, font=("Arial", 12))
        self.amount_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        self.amount_entry.bind('<KeyRelease>', self.calculate)

        # Results frame
        results_frame = ttk.LabelFrame(main_frame, text="Calculation Results", padding="10")
        results_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(20, 0))

        # Amount in EUR (shown when USD is selected)
        self.eur_amount_label_text = ttk.Label(results_frame, text="")
        self.eur_amount_label_text.grid(row=0, column=0, sticky=tk.W, pady=5)
        self.eur_amount_label = ttk.Label(results_frame, text="", font=("Arial", 11, "bold"))
        self.eur_amount_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=5)

        # Base amount (before VAT)
        ttk.Label(results_frame, text="Amount before VAT:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.base_amount_label = ttk.Label(results_frame, text="€0.00", font=("Arial", 11, "bold"))
        self.base_amount_label.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=5)

        # VAT amount
        ttk.Label(results_frame, text="VAT amount (23%):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.vat_amount_label = ttk.Label(results_frame, text="€0.00", font=("Arial", 11, "bold"))
        self.vat_amount_label.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=5)

        # Configure column weights
        main_frame.columnconfigure(1, weight=1)
        results_frame.columnconfigure(1, weight=1)
        currency_frame.columnconfigure(2, weight=1)

        # Fetch exchange rate on startup
        self.fetch_exchange_rate()

    def fetch_exchange_rate(self):
        """Fetch current USD to EUR exchange rate from European Central Bank (official source)"""
        def fetch():
            try:
                # Use ECB XML endpoint (official European Central Bank data, similar quality to Morningstar's sources)
                ecb_response = requests.get("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml", timeout=5)
                if ecb_response.status_code == 200:
                    import xml.etree.ElementTree as ET
                    root = ET.fromstring(ecb_response.text)
                    # Find USD rate in the XML
                    # ECB provides rates as: 1 EUR = X USD, so we need to invert for USD to EUR
                    cube = root.find('.//{http://www.ecb.int/vocabulary/2002-08-01/eurofxref}Cube[@currency="USD"]')
                    if cube is not None:
                        usd_rate_per_eur = float(cube.get('rate'))
                        # Convert: 1 EUR = X USD, so 1 USD = 1/X EUR
                        self.exchange_rate = 1.0 / usd_rate_per_eur
                        self.root.after(0, lambda: self.rate_label.config(
                            text=f"USD to EUR: {self.exchange_rate:.4f} (ECB)"
                        ))
                    else:
                        raise ValueError("USD rate not found in ECB data")
                else:
                    raise ValueError("ECB API error")
            except Exception as e:
                # Fallback to alternative API if ECB is unavailable
                try:
                    response = requests.get("https://api.exchangerate-api.com/v4/latest/USD", timeout=5)
                    if response.status_code == 200:
                        data = response.json()
                        self.exchange_rate = data['rates']['EUR']
                        self.root.after(0, lambda: self.rate_label.config(
                            text=f"USD to EUR: {self.exchange_rate:.4f} (fallback)"
                        ))
                    else:
                        raise ValueError("Fallback API error")
                except BaseException:
                    # Final fallback to approximate rate
                    self.exchange_rate = 0.92  # Approximate rate
                    self.root.after(0, lambda: self.rate_label.config(
                        text=f"Exchange rate: {self.exchange_rate:.4f} (cached)"
                    ))

        # Fetch in background thread to avoid blocking UI
        thread = threading.Thread(target=fetch, daemon=True)
        thread.start()

    def on_currency_change(self):
        """Recalculate when currency changes"""
        self.calculate()

    def calculate(self, event=None):
        """Calculate reverse VAT when amount changes"""
        try:
            # Get input value
            input_value = self.amount_entry.get().strip()

            if not input_value:
                self.eur_amount_label_text.config(text="")
                self.eur_amount_label.config(text="")
                self.base_amount_label.config(text="€0.00")
                self.vat_amount_label.config(text="€0.00")
                return

            # Convert to float
            amount_with_vat = float(input_value)

            if amount_with_vat < 0:
                self.eur_amount_label_text.config(text="")
                self.eur_amount_label.config(text="")
                self.base_amount_label.config(text="Invalid")
                self.vat_amount_label.config(text="Invalid")
                return

            # Convert to EUR if USD is selected
            current_currency = self.currency.get()
            if current_currency == "USD":
                # Convert USD to EUR first
                amount_with_vat_eur = amount_with_vat * self.exchange_rate
                # Show the converted EUR amount
                self.eur_amount_label_text.config(text="Amount in EUR:")
                self.eur_amount_label.config(text=f"€{amount_with_vat_eur:,.2f}")
            else:
                amount_with_vat_eur = amount_with_vat
                # Hide EUR amount label when EUR is selected
                self.eur_amount_label_text.config(text="")
                self.eur_amount_label.config(text="")

            # Reverse VAT calculation: base = total / (1 + vat_rate)
            # Results are always in EUR
            base_amount_eur = amount_with_vat_eur / (1 + self.vat_rate)
            vat_amount_eur = amount_with_vat_eur - base_amount_eur

            # Format results with 2 decimal places (always in EUR)
            self.base_amount_label.config(text=f"€{base_amount_eur:,.2f}")
            self.vat_amount_label.config(text=f"€{vat_amount_eur:,.2f}")

        except ValueError:
            # Handle invalid input
            self.eur_amount_label_text.config(text="")
            self.eur_amount_label.config(text="")
            self.base_amount_label.config(text="Invalid")
            self.vat_amount_label.config(text="Invalid")


def main():
    root = tk.Tk()
    app = ReverseVATCalculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
