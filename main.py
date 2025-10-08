import simpy
import random
import pandas as pd
import os
from datetime import datetime

class DriveThruSimulation:
    def __init__(self, config):
        # Parametry probabilistyczne
        self.arrival_mean = config['arrival_mean']  # Średni czas między przyjazdami (w sekundach)
        self.order_mean = 45  # Średni czas składania zamówienia (w sekundach)
        self.order_std = 15   # Odchylenie standardowe czasu składania zamówienia
        self.prep_mean = 180  # Średni czas przygotowania (w sekundach)
        self.prep_std = 30    # Odchylenie standardowe czasu przygotowania
        self.serve_mean = 30  # Średni czas wydawania (w sekundach)
        self.serve_std = 10   # Odchylenie standardowe czasu wydawania
        
        # Parametry deterministyczne
        self.num_order_windows = config['num_order_windows']
        self.num_serving_windows = config['num_serving_windows']
        self.drive_time = 15  # Czas przejazdu między okienkami
        self.restaurant_type = config['restaurant_type']  # 1 lub 2
        
        # Statystyki
        self.results = []
        
        # Inicjalizacja środowiska
        self.env = simpy.Environment()
        self.order_windows = simpy.Resource(self.env, capacity=self.num_order_windows)
        self.payment_window = simpy.Resource(self.env, capacity=1) if self.restaurant_type == 2 else None
        self.serving_windows = simpy.Resource(self.env, capacity=self.num_serving_windows)
        
    def generate_service_time(self, mean, std):
        """Generuje czas obsługi z rozkładu normalnego z obcięciem od dołu w 0"""
        time = random.gauss(mean, std)
        return max(time, 0)
    
    def car(self, car_id):
        """Proces obsługi pojedynczego samochodu"""
        arrival_time = self.env.now
        queue_length = len(self.order_windows.queue)
        
        # Składanie zamówienia
        with self.order_windows.request() as request:
            yield request
            order_time = self.generate_service_time(self.order_mean, self.order_std)
            yield self.env.timeout(order_time)
            
        # Przejazd do kolejnego okienka
        yield self.env.timeout(self.drive_time)
            
        # Płatność (tylko dla Typu 2)
        payment_time = 0
        if self.restaurant_type == 2:
            with self.payment_window.request() as request:
                yield request
                payment_time = self.generate_service_time(20, 10)
                yield self.env.timeout(payment_time)
            yield self.env.timeout(self.drive_time)
        
        # Oczekiwanie na przygotowanie zamówienia
        prep_time = self.generate_service_time(self.prep_mean, self.prep_std)
        yield self.env.timeout(prep_time)
        
        # Wydawanie zamówienia
        with self.serving_windows.request() as request:
            yield request
            serve_time = self.generate_service_time(self.serve_mean, self.serve_std)
            yield self.env.timeout(serve_time)
            
        departure_time = self.env.now
        
        # Zapisanie wyników
        self.results.append({
            'car_id': car_id,
            'arrival_time': arrival_time,
            'departure_time': departure_time,
            'total_time': departure_time - arrival_time,
            'queue_length': queue_length,
            'order_time': order_time,
            'payment_time': payment_time,
            'prep_time': prep_time,
            'serve_time': serve_time
        })
        
    def car_generator(self):
        """Generator samochodów"""
        car_id = 0
        while True:
            yield self.env.timeout(random.expovariate(1.0/self.arrival_mean))
            self.env.process(self.car(car_id))
            car_id += 1
            
    def run(self, simulation_time):
        """Uruchomienie symulacji"""
        self.env.process(self.car_generator())
        self.env.run(until=simulation_time)
        
    def get_results(self):
        """Obliczenie wskaźników jakości"""
        df = pd.DataFrame(self.results)
        
        total_time = df['departure_time'].max()
        num_cars = len(df)
        
        metrics = {
            'throughput_per_hour': (num_cars / total_time) * 3600,
            'avg_service_time': df['total_time'].mean(),
            'avg_queue_length': df['queue_length'].mean(),
            'max_queue_length': df['queue_length'].max(),
            'avg_wait_time': df['total_time'].mean() - (df['order_time'] + df['payment_time'] + df['prep_time'] + df['serve_time']).mean()
        }
        
        return metrics, df

def run_experiment(params):
    """Przeprowadzenie pojedynczego eksperymentu"""
    sim = DriveThruSimulation(params)
    sim.run(simulation_time=8*3600)  # 8 godzin
    metrics, df = sim.get_results()
    metrics.update(params)
    return metrics, df

def generate_experiment_plan():
    """Generowanie planu eksperymentu"""
    plans = []
    for restaurant_type in [1, 2]:  # Typ restauracji
        for num_order in [1, 2]:    # Liczba okienek zamówień
            for num_serving in [1, 2, 3]:  # Liczba okienek wydawania
                for arrival_mean in [120, 180, 300]:  # Czasy między przyjazdami (2-5 min)
                    plans.append({
                        'restaurant_type': restaurant_type,
                        'num_order_windows': num_order,
                        'num_serving_windows': num_serving,
                        'arrival_mean': arrival_mean
                    })
    return plans

def clear_screen():
    """Czyści ekran konsoli"""
    os.system('cls' if os.name == 'nt' else 'clear')

def display_menu():
    """Wyświetla menu główne"""
    clear_screen()
    print("\n=== SYMULACJA DRIVE-THRU McDONALD'S ===")
    print("\n1. Uruchom pojedynczą symulację")
    print("2. Przeprowadź pełen eksperyment")
    print("3. Przejdź do analizy wyników")
    print("4. Wyjście")
    print("\nWybierz opcję (1-4): ")

def run_single_simulation():
    """Przeprowadza pojedynczą symulację z parametrami od użytkownika"""
    clear_screen()
    print("\n=== POJEDYNCZA SYMULACJA ===")
    
    params = {
        'restaurant_type': int(input("Podaj typ restauracji (1 lub 2): ")),
        'num_order_windows': int(input("Podaj liczbę okienek zamówień (1 lub 2): ")),
        'num_serving_windows': int(input("Podaj liczbę okienek wydawania (1-3): ")),
        'arrival_mean': float(input("Podaj średni czas między przyjazdami (w sekundach): "))
    }
    
    print("\nUruchamiam symulację...")
    metrics, df = run_experiment(params)
    
    print("\nWyniki symulacji:")
    for key, value in metrics.items():
        if isinstance(value, float):
            print(f"{key}: {value:.2f}")
        else:
            print(f"{key}: {value}")
    
    input("\nNaciśnij Enter, aby kontynuować...")

def run_full_experiment():
    """Przeprowadza pełen eksperyment według planu"""
    clear_screen()
    print("\n=== PEŁEN EKSPERYMENT ===")
    
    all_results = []
    plans = generate_experiment_plan()
    
    total_experiments = len(plans) * 3
    current_experiment = 0
    
    print(f"\nLiczba zaplanowanych eksperymentów: {total_experiments}")
    input("Naciśnij Enter, aby rozpocząć...")
    
    for plan in plans:
        for repetition in range(3):
            current_experiment += 1
            print(f"\rPostęp: {current_experiment}/{total_experiments} "
                  f"({(current_experiment/total_experiments*100):.1f}%)", end="")
            
            metrics, _ = run_experiment(plan)
            metrics['repetition'] = repetition
            all_results.append(metrics)
    
    results_df = pd.DataFrame(all_results)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f'experiment_results_{timestamp}.csv'
    results_df.to_csv(filename, index=False)
    
    print(f"\n\nEksperyment zakończony. Wyniki zapisano do pliku '{filename}'")
    input("\nNaciśnij Enter, aby kontynuować...")

def main():
    """Główna pętla programu"""
    while True:
        display_menu()
        choice = input().strip()
        
        if choice == '1':
            run_single_simulation()
        elif choice == '2':
            run_full_experiment()
        elif choice == '3':
            print("\nUruchom analyze.py aby przeprowadzić analizę wyników.")
            input("\nNaciśnij Enter, aby kontynuować...")
        elif choice == '4':
            print("\nDo widzenia!")
            break
        else:
            print("\nNiepoprawny wybór. Spróbuj ponownie.")
            input("\nNaciśnij Enter, aby kontynuować...")

if __name__ == "__main__":
    main()