import requests
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk
from tkinter.scrolledtext import ScrolledText
import os
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


def get_forecast(city_name: str, api_key: str):
    """Fetch 5-day forecast data from OpenWeather API."""
    if not api_key:
        return None, "Error: API key is missing. Please set OPENWEATHER_API_KEY."

    url = f'https://api.openweathermap.org/data/2.5/forecast?q={city_name}&appid={api_key}&units=metric'
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException as e:
        return None, f"Network error: {e}"

    if response.status_code == 200:
        forecast_data = []
        for entry in data['list'][:10]:  # Next ~30 hours (10 slots)
            dt_txt = entry['dt_txt']
            temp = entry['main']['temp']
            desc = entry['weather'][0]['description'].capitalize()
            forecast_data.append((dt_txt, temp, desc))
        return forecast_data, None
    else:
        return None, f"Error: {response.status_code} - {data.get('message', 'Unknown error')}"


def show_weather():
    city = city_entry.get().strip()
    if not city:
        messagebox.showwarning("Input Error", "Please enter a city name.")
        return

    get_button.config(state=tk.DISABLED)

    api_key = os.getenv("OPENWEATHER_API_KEY") or "084e3495ac20f35552e1d0c5166e1bf4"

    forecast_data, error = get_forecast(city, api_key)

    output_forecast.delete("1.0", tk.END)
    if error:
        output_forecast.insert(tk.END, error)
    else:
        # Show forecast text
        for dt_txt, temp, desc in forecast_data:
            output_forecast.insert(tk.END, f"{dt_txt}: {temp}°C, {desc}\n")

        # Plot temperature trend
        times = [datetime.strptime(dt, "%Y-%m-%d %H:%M:%S") for dt, _, _ in forecast_data]
        temps = [temp for _, temp, _ in forecast_data]

        fig = Figure(figsize=(5, 3), dpi=100)
        ax = fig.add_subplot(111)
        ax.plot(times, temps, marker="o", color="orange", linestyle="-")
        ax.set_title(f"Temperature Trend for {city}")
        ax.set_xlabel("Time")
        ax.set_ylabel("Temp (°C)")
        ax.grid(True)

        # Clear old chart if exists
        for widget in chart_frame.winfo_children():
            widget.destroy()

        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack()

    get_button.config(state=tk.NORMAL)


# --- GUI Setup ---
root = tk.Tk()
root.title("Weather App with Charts")
root.geometry("600x600")
root.configure(bg="#87CEEB")

title_label = tk.Label(root, text="🌤 Weather Dashboard 🌦", font=("Arial", 16, "bold"),
                       bg="#4682B4", fg="white", pady=10)
title_label.pack(fill="x")

frame_input = tk.Frame(root, bg="#87CEEB")
frame_input.pack(pady=10)

tk.Label(frame_input, text="Enter City Name:", font=("Arial", 10, "bold"),
         bg="#87CEEB", fg="#2F4F4F").pack(side="left", padx=5)

city_entry = tk.Entry(frame_input, width=30, font=("Arial", 10), bg="#F0F8FF", fg="#000080")
city_entry.pack(side="left", padx=5)
city_entry.focus()

get_button = tk.Button(root, text="Get Forecast", command=show_weather,
                       font=("Arial", 10, "bold"), bg="#FFD700", fg="black",
                       activebackground="#FFA500", activeforeground="white")
get_button.pack(pady=10)

output_forecast = ScrolledText(root, height=10, width=70, font=("Consolas", 10),
                               bg="#FFFACD", fg="#000000")
output_forecast.pack(pady=10)

chart_frame = tk.Frame(root, bg="#87CEEB")
chart_frame.pack(pady=10, fill="both", expand=True)

root.bind('<Return>', lambda event: show_weather())

root.mainloop()