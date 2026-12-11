import numpy as np
import matplotlib.pyplot as plt
import os

FILENAME = "rx_recv.pcm"
SAMPLE_RATE = 1e6 

def load_iq_from_txt(filename):
    if not os.path.exists(filename):
        print(f"Ошибка: Файл '{filename}' не найден!")
        return None, None

    try:
        data = np.fromfile(filename, dtype='<i2')

        if len(data) % 2 != 0:
            data = data[:-1]

        if len(data) == 0:
            print("Файл пуст.")
            return None, None

        i_vals = data[0::2]
        q_vals = data[1::2]

        return i_vals, q_vals

    except Exception as e:
        print(f"Ошибка при чтении файла: {e}")
        return None, None

def main():
    print(f"Загрузка данных из {FILENAME}...")
    I, Q = load_iq_from_txt(FILENAME)   
    if I is None or Q is None:
        return
    num_samples = len(I)
    duration_sec = num_samples / SAMPLE_RATE  
    print(f"Загружено сэмплов: {num_samples}")
    print(f"Длительность записи: {duration_sec:.4f} сек")
    print(f"Мин/Макс I: {np.min(I)} / {np.max(I)}")
    print(f"Мин/Макс Q: {np.min(Q)} / {np.max(Q)}")
    signal_complex = I + 1j * Q

    t = np.arange(num_samples) / SAMPLE_RATE
    
    MAX_POINTS_TO_PLOT =  8159232
    MIN_POINTS_TO_PLOT = 1000
    if num_samples > MAX_POINTS_TO_PLOT:
        print(f"Рисуем {MIN_POINTS_TO_PLOT}:{MAX_POINTS_TO_PLOT}.")
        t_plot = t[MIN_POINTS_TO_PLOT:MAX_POINTS_TO_PLOT]
        i_plot = I[MIN_POINTS_TO_PLOT:MAX_POINTS_TO_PLOT]
        q_plot = Q[MIN_POINTS_TO_PLOT:MAX_POINTS_TO_PLOT]
    else:
        t_plot = t
        i_plot = I
        q_plot = Q

    plt.figure(figsize=(12, 6))
    plt.plot(t_plot, i_plot, color='blue', linewidth=0.8, label='I (реальная часть)')
    plt.plot(t_plot, q_plot, color='red', linewidth=0.8, label='Q (мнимая часть)', alpha=0.7)
    plt.title('Принятый сигнал: I и Q во времени')
    plt.xlabel('Время [сек]')
    plt.ylabel('Значение (ADU)')
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend()
    plt.tight_layout()
    plt.figure(figsize=(12, 6))
    
    window = np.hamming(num_samples)
    fft_result = np.fft.fftshift(np.fft.fft(signal_complex * window))
    freqs = np.fft.fftshift(np.fft.fftfreq(num_samples, d=1/SAMPLE_RATE))

    magnitude_db = 20 * np.log10(np.abs(fft_result) + 1e-9)
    
    plt.plot(freqs / 1e6, magnitude_db, color='red', linewidth=0.8)
    plt.title('Спектр принятого сигнала (FFT)')
    plt.xlabel('Частота [МГц] (относительно несущей)')
    plt.ylabel('Мощность [дБ]')
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.xlim(-0.5, 0.5) 
    plt.tight_layout()

    ig, axes = plt.subplots(5, 2, figsize=(14, 20))

    for k in range(10):
        ax = axes[k // 2, k % 2]

        i_subset = i_plot[k::10]
        q_subset = q_plot[k::10]

        ax.scatter(i_subset, q_subset,
                   color='green', s=2, alpha=0.6)

        ax.set_title(f'Созвездие: элементы {k}, {k+10}, {k+20}...')
        ax.set_xlabel('I')
        ax.set_ylabel('Q')
        ax.grid(True, linestyle='--', alpha=0.7)
        ax.axis('equal')

    plt.suptitle('Созвездия IQ по 10 последовательностям', fontsize=15)
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()