// Dashboard JavaScript - Gerenciamento de gráficos e símbolos

// Estado da aplicação
let selectedSymbols = [];
let chart = null;
let abortController = null;

// Cores para os símbolos (gradientes vibrantes)
const COLORS = [
    'rgb(99, 102, 241)',   // Indigo
    'rgb(236, 72, 153)',   // Pink
    'rgb(34, 197, 94)',    // Green
    'rgb(251, 146, 60)',   // Orange
    'rgb(168, 85, 247)',   // Purple
    'rgb(14, 165, 233)',   // Sky
    'rgb(234, 179, 8)',    // Yellow
    'rgb(239, 68, 68)',    // Red
    'rgb(6, 182, 212)',    // Cyan
    'rgb(132, 204, 22)',   // Lime
];

/**
 * Alterna a seleção de um símbolo
 */
function toggleSymbol(symbol) {
    const btn = document.querySelector(`[data-symbol="${symbol}"]`);

    if (selectedSymbols.includes(symbol)) {
        // Remove símbolo
        selectedSymbols = selectedSymbols.filter(s => s !== symbol);
        btn.classList.remove('active');
    } else {
        // Adiciona símbolo (máximo 5 para não poluir o gráfico)
        if (selectedSymbols.length >= 5) {
            alert('Você pode selecionar no máximo 5 símbolos por vez');
            return;
        }
        selectedSymbols.push(symbol);
        btn.classList.add('active');
    }

    // Atualiza gráfico automaticamente se houver símbolos selecionados
    if (selectedSymbols.length > 0) {
        updateChart();
    } else {
        // Limpa gráfico se nenhum símbolo selecionado
        if (chart) {
            chart.destroy();
            chart = null;
        }
    }
}

/**
 * Limpa toda a seleção e o gráfico
 */
function clearAll() {
    // Cancela busca em andamento se houver
    cancelUpdate();

    // Desmarca todos os botões
    document.querySelectorAll('.symbol-btn.active').forEach(btn => {
        btn.classList.remove('active');
    });

    // Reseta estado
    selectedSymbols = [];

    // Destrói gráfico
    if (chart) {
        chart.destroy();
        chart = null;
    }
}

/**
 * Cancela a atualização em andamento
 */
function cancelUpdate() {
    if (abortController) {
        abortController.abort();
        abortController = null;

        // Esconde loading
        const loading = document.getElementById('loading');
        if (loading) loading.classList.remove('active');

        // Esconde botão de cancelar nos controles
        const cancelBtnControls = document.getElementById('cancel-btn-controls');
        if (cancelBtnControls) cancelBtnControls.style.display = 'none';

        console.log('Busca cancelada pelo usuário');
    }
}

/**
 * Busca dados da API e atualiza o gráfico
 */
async function updateChart() {
    if (selectedSymbols.length === 0) {
        return;
    }

    const days = document.getElementById('days').value;
    const loading = document.getElementById('loading');

    // Cancela busca anterior se houver
    if (abortController) {
        abortController.abort();
    }

    // Cria novo controller para esta busca
    abortController = new AbortController();
    const signal = abortController.signal;

    // Mostra loading overlay (o botão interno aparecerá automaticamente)
    loading.classList.add('active');

    // Mostra botão de cancelar nos controles
    const cancelBtnControls = document.getElementById('cancel-btn-controls');
    if (cancelBtnControls) cancelBtnControls.style.display = 'inline-block';

    try {
        // Monta query string com múltiplos símbolos
        const params = new URLSearchParams();
        selectedSymbols.forEach(symbol => params.append('symbols', symbol));
        params.append('days', days);

        // Faz requisição com signal de cancelamento
        const response = await fetch(`/dashboard/api/prices?${params.toString()}`, { signal });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Erro ao buscar dados');
        }

        const data = await response.json();

        // Renderiza gráfico
        renderChart(data);

    } catch (error) {
        if (error.name === 'AbortError') {
            // Ignora erro de cancelamento proposital
            return;
        }
        console.error('Erro:', error);
        alert(`Erro ao carregar dados: ${error.message}`);
    } finally {
        // Só remove loading se for o controller atual
        if (abortController && abortController.signal === signal) {
            loading.classList.remove('active');

            // Esconde botão de cancelar nos controles
            const cancelBtnControls = document.getElementById('cancel-btn-controls');
            if (cancelBtnControls) cancelBtnControls.style.display = 'none';

            abortController = null;
        }
    }
}

/**
 * Renderiza o gráfico com Chart.js
 */
function renderChart(data) {
    try {
        const ctx = document.getElementById('priceChart').getContext('2d');

        // Destrói gráfico anterior se existir
        if (chart) {
            chart.destroy();
        }

        // Prepara datasets
        const datasets = [];
        let allDates = new Set();

        selectedSymbols.forEach((symbol, index) => {
            const symbolData = data[symbol] || [];

            if (symbolData.length === 0) {
                console.warn(`Sem dados para ${symbol}`);
                return;
            }

            // Coleta todas as datas
            symbolData.forEach(item => allDates.add(item.date));

            // Cria dataset
            datasets.push({
                label: symbol,
                data: symbolData.map(item => ({
                    x: item.date,
                    y: item.value
                })),
                borderColor: COLORS[index % COLORS.length],
                backgroundColor: COLORS[index % COLORS.length] + '20',
                borderWidth: 3,
                tension: 0.4,
                pointRadius: 0,
                pointHoverRadius: 6,
                pointHoverBackgroundColor: COLORS[index % COLORS.length],
                pointHoverBorderColor: '#fff',
                pointHoverBorderWidth: 2,
            });
        });

        // Valida se há dados para renderizar
        if (datasets.length === 0) {
            throw new Error('Nenhum dado disponível para os símbolos selecionados');
        }

        // Verifica se o Chart.js está disponível
        if (typeof Chart === 'undefined') {
            throw new Error('A biblioteca Chart.js não foi carregada corretamente. Por favor, recarregue a página.');
        }

        // Cria gráfico
        chart = new Chart(ctx, {
            type: 'line',
            data: { datasets },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                interaction: {
                    mode: 'index',
                    intersect: false,
                },
                plugins: {
                    title: {
                        display: true,
                        text: 'Performance Normalizada (Base 100)',
                        color: '#e5e5e5',
                        font: {
                            size: 18,
                            weight: 'bold'
                        },
                        padding: 20
                    },
                    legend: {
                        display: true,
                        position: 'top',
                        labels: {
                            color: '#a3a3a3',
                            font: {
                                size: 13,
                                weight: '600'
                            },
                            padding: 15,
                            usePointStyle: true,
                            pointStyle: 'circle'
                        }
                    },
                    tooltip: {
                        backgroundColor: 'rgba(30, 30, 40, 0.95)',
                        titleColor: '#e5e5e5',
                        bodyColor: '#e5e5e5',
                        borderColor: '#404050',
                        borderWidth: 1,
                        padding: 12,
                        displayColors: true,
                        callbacks: {
                            label: function (context) {
                                return `${context.dataset.label}: ${context.parsed.y.toFixed(2)}`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        type: 'time',
                        time: {
                            unit: 'day',
                            displayFormats: {
                                day: 'dd/MM/yyyy'
                            }
                        },
                        grid: {
                            color: '#2a2a35',
                            drawBorder: false
                        },
                        ticks: {
                            color: '#a3a3a3',
                            font: {
                                size: 11
                            }
                        }
                    },
                    y: {
                        beginAtZero: false,
                        grid: {
                            color: '#2a2a35',
                            drawBorder: false
                        },
                        ticks: {
                            color: '#a3a3a3',
                            font: {
                                size: 11
                            },
                            callback: function (value) {
                                return value.toFixed(0);
                            }
                        }
                    }
                }
            }
        });
    } catch (error) {
        console.error('Erro ao renderizar gráfico:', error);
        alert(`Erro ao renderizar gráfico: ${error.message}\n\nVerifique se todas as bibliotecas necessárias foram carregadas.`);
        throw error; // Re-throw para que o erro seja capturado pelo updateChart
    }
}

// Inicialização
document.addEventListener('DOMContentLoaded', () => {
    console.log('Dashboard carregado');
});
