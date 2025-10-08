import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from datetime import datetime
import os

class DriveThruAnalyzer:
    def __init__(self, results_df):
        self.df = results_df
        
    def plot_throughput_comparison(self):
        """Porównanie przepustowości dla różnych konfiguracji"""
        plt.figure(figsize=(12, 6))
        sns.boxplot(x='num_order_windows', y='throughput_per_hour',
                   hue='restaurant_type', data=self.df)
        plt.title('Przepustowość systemu dla różnych konfiguracji')
        plt.xlabel('Liczba okienek zamówień')
        plt.ylabel('Liczba obsłużonych klientów na godzinę')
        plt.savefig('throughput_comparison.png')
        plt.close()
        
    def plot_queue_lengths(self):
        """Analiza długości kolejek"""
        plt.figure(figsize=(12, 6))
        sns.boxplot(x='num_order_windows', y='avg_queue_length',
                   hue='num_serving_windows', data=self.df)
        plt.title('Średnia długość kolejki')
        plt.xlabel('Liczba okienek zamówień')
        plt.ylabel('Średnia długość kolejki')
        plt.savefig('queue_lengths.png')
        plt.close()
        
    def plot_service_times(self):
        """Analiza czasów obsługi"""
        plt.figure(figsize=(12, 6))
        sns.violinplot(x='restaurant_type', y='avg_service_time',
                      hue='num_order_windows', data=self.df)
        plt.title('Rozkład czasów obsługi')
        plt.xlabel('Typ restauracji')
        plt.ylabel('Średni czas obsługi (s)')
        plt.savefig('service_times.png')
        plt.close()
        
    def plot_arrival_impact(self):
        """Wpływ częstotliwości przyjazdów na wydajność"""
        plt.figure(figsize=(12, 6))
        sns.lineplot(x='arrival_mean', y='throughput_per_hour',
                    hue='num_order_windows', style='restaurant_type',
                    data=self.df)
        plt.title('Wpływ czasu między przyjazdami na przepustowość')
        plt.xlabel('Średni czas między przyjazdami (s)')
        plt.ylabel('Przepustowość (klientów/h)')
        plt.savefig('arrival_impact.png')
        plt.close()

def clear_screen():
    """Czyści ekran konsoli"""
    os.system('cls' if os.name == 'nt' else 'clear')

def display_menu():
    """Wyświetla menu analizy"""
    clear_screen()
    print("\n=== ANALIZA WYNIKÓW SYMULACJI DRIVE-THRU ===")
    print("\n1. Wczytaj wyniki")
    print("2. Pokaż podstawowe statystyki")
    print("3. Generuj wykresy")
    print("4. Przeprowadź analizę statystyczną")
    print("5. Generuj raport końcowy")
    print("6. Wyjście")
    print("\nWybierz opcję (1-6): ")

def load_results():
    """Wczytuje wyniki z pliku CSV"""
    files = [f for f in os.listdir('.') if f.startswith('experiment_results_') and f.endswith('.csv')]
    
    if not files:
        print("\nNie znaleziono plików z wynikami!")
        return None
        
    print("\nDostępne pliki z wynikami:")
    for i, file in enumerate(files, 1):
        print(f"{i}. {file}")
        
    choice = int(input("\nWybierz numer pliku: ")) - 1
    if 0 <= choice < len(files):
        df = pd.read_csv(files[choice])
        print(f"\nWczytano dane z pliku {files[choice]}")
        return df
    else:
        print("\nNieprawidłowy wybór!")
        return None

def show_basic_stats(df):
    """Wyświetla podstawowe statystyki"""
    if df is None:
        print("\nNajpierw wczytaj dane!")
        return
        
    print("\n=== PODSTAWOWE STATYSTYKI ===")
    
    print("\nPrzepustowość systemu:")
    print(df['throughput_per_hour'].describe())
    
    print("\nŚredni czas obsługi:")
    print(df['avg_service_time'].describe())
    
    print("\nŚrednia długość kolejki:")
    print(df['avg_queue_length'].describe())
    
    print("\nStatystyki według typu restauracji:")
    print(df.groupby('restaurant_type')['throughput_per_hour'].describe())
    
    input("\nNaciśnij Enter, aby kontynuować...")

def generate_plots(df):
    """Generuje wszystkie wykresy"""
    if df is None:
        print("\nNajpierw wczytaj dane!")
        return
        
    print("\nGenerowanie wykresów...")
    analyzer = DriveThruAnalyzer(df)
    
    analyzer.plot_throughput_comparison()
    print("1. Wykres porównania przepustowości - zapisano")
    
    analyzer.plot_queue_lengths()
    print("2. Wykres długości kolejek - zapisano")
    
    analyzer.plot_service_times()
    print("3. Wykres czasów obsługi - zapisano")
    
    analyzer.plot_arrival_impact()
    print("4. Wykres wpływu częstotliwości przyjazdów - zapisano")
    
    print("\nWszystkie wykresy zostały zapisane w bieżącym katalogu.")
    input("\nNaciśnij Enter, aby kontynuować...")

def perform_statistical_analysis(df):
    """Przeprowadza analizę statystyczną"""
    if df is None:
        print("\nNajpierw wczytaj dane!")
        return
        
    print("\n=== ANALIZA STATYSTYCZNA ===")
    
    # Test hipotezy o zwiększeniu przepustowości
    type1_throughput = df[df['num_order_windows'] == 1]['throughput_per_hour']
    type2_throughput = df[df['num_order_windows'] == 2]['throughput_per_hour']
    
    t_stat, p_value = stats.ttest_ind(type1_throughput, type2_throughput)
    improvement = (type2_throughput.mean() - type1_throughput.mean()) / type1_throughput.mean() * 100
    
    print("\nTest hipotezy o zwiększeniu przepustowości:")
    print(f"Statystyka t: {t_stat:.3f}")
    print(f"Wartość p: {p_value:.3f}")
    print(f"Procentowa poprawa: {improvement:.1f}%")
    
    # ANOVA dla liczby okienek wydawania
    f_stat, p_value = stats.f_oneway(
        df[df['num_serving_windows'] == 1]['throughput_per_hour'],
        df[df['num_serving_windows'] == 2]['throughput_per_hour'],
        df[df['num_serving_windows'] == 3]['throughput_per_hour']
    )
    
    print("\nANOVA dla liczby okienek wydawania:")
    print(f"Statystyka F: {f_stat:.3f}")
    print(f"Wartość p: {p_value:.3f}")
    
    input("\nNaciśnij Enter, aby kontynuować...")

def generate_report(df):
    """Generuje raport końcowy"""
    if df is None:
        print("\nNajpierw wczytaj dane!")
        return
        
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f'raport_koncowy_{timestamp}.txt'
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("=== RAPORT KOŃCOWY SYMULACJI DRIVE-THRU ===\n\n")
        
        f.write("1. OGÓLNE STATYSTYKI\n")
        f.write("Przepustowość systemu:\n")
        f.write(str(df['throughput_per_hour'].describe()) + "\n\n")
        
        f.write("2. WYNIKI WEDŁUG TYPU RESTAURACJI\n")
        f.write(str(df.groupby('restaurant_type')['throughput_per_hour'].describe()) + "\n\n")
        
        f.write("3. WYNIKI WEDŁUG KONFIGURACJI\n")
        f.write(str(df.groupby(['num_order_windows', 'num_serving_windows'])
                ['throughput_per_hour'].describe()) + "\n\n")
        
        # Analiza statystyczna
        type1_throughput = df[df['num_order_windows'] == 1]['throughput_per_hour']
        type2_throughput = df[df['num_order_windows'] == 2]['throughput_per_hour']
        t_stat, p_value = stats.ttest_ind(type1_throughput, type2_throughput)
        improvement = (type2_throughput.mean() - type1_throughput.mean()) / type1_throughput.mean() * 100
        
        f.write("4. WYNIKI ANALIZY STATYSTYCZNEJ\n")
        f.write(f"Test t dla różnicy przepustowości:\n")
        f.write(f"Statystyka t: {t_stat:.3f}\n")
        f.write(f"Wartość p: {p_value:.3f}\n")
        f.write(f"Poprawa wydajności: {improvement:.1f}%\n")
    
    print(f"\nRaport został zapisany do pliku: {filename}")
    input("\nNaciśnij Enter, aby kontynuować...")

def main():
    """Główna pętla programu"""
    df = None
    while True:
        display_menu()
        choice = input().strip()
        
        if choice == '1':
            df = load_results()
            if df is not None:
                input("\nNaciśnij Enter, aby kontynuować...")
        elif choice == '2':
            show_basic_stats(df)
        elif choice == '3':
            generate_plots(df)
        elif choice == '4':
            perform_statistical_analysis(df)
        elif choice == '5':
            generate_report(df)
        elif choice == '6':
            print("\nDo widzenia!")
            break
        else:
            print("\nNiepoprawny wybór. Spróbuj ponownie.")
            input("\nNaciśnij Enter, aby kontynuować...")

if __name__ == "__main__":
    main()