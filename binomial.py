import streamlit as st
import numpy as np

# --- Your BinomialModel class here ---
class BinomialModel:
    def __init__(self, T, K, S, sigma, r, N, option_type, option_nature):
        self.T = T
        self.K = K
        self.S = S
        self.sigma = sigma
        self.r = r
        self.N = N
        self.option_type = option_type
        self.option_nature = option_nature
        self.delta_t = self.T / self.N
        self.u = np.exp(self.sigma * np.sqrt(self.delta_t))
        self.d = 1 / self.u
        self.R = np.exp(self.r * self.delta_t)
        self.q = (self.R - self.d) / (self.u - self.d)
        self.price_tree = np.zeros((self.N + 1, self.N + 1))
        self.option_tree = np.zeros((self.N + 1, self.N + 1))
        self._build_stock_tree()
    def _build_stock_tree(self):
        for j in range(self.N + 1):
                self.price_tree[self.N, j] = self.S * (self.u ** j) * (self.d ** (self.N - j))
    def calculate_price(self):
        if self.option_type.lower() == 'call':
            self.option_tree[self.N] = np.maximum(0, self.price_tree[self.N] - self.K)
        else:
            self.option_tree[self.N] = np.maximum(0, self.K - self.price_tree[self.N])
        for j in range(self.N - 1, -1, -1):
            for i in range(j + 1):
                self.option_tree[j, i] = (self.q * self.option_tree[j + 1, i + 1] +(1 - self.q) * self.option_tree[j + 1, i]) / self.R
                self.price_tree[j, i] = self.S * (self.u ** i) * (self.d ** (j - i))
                if self.option_nature.lower() == 'american':
                    if self.option_type.lower() == 'call':
                        exercise = self.price_tree[j, i] - self.K
                    else:
                        exercise = self.K - self.price_tree[j, i]
                    self.option_tree[j, i] = max(self.option_tree[j, i], exercise)
                else:
                    self.option_tree[j, i] = self.option_tree[j, i]
        return self.option_tree[0, 0]

# --- Your TrinomialModel class here ---
class TrinomialModel:
    def __init__(self, T, K, S, sigma, r, N, option_type, option_nature):
        self.T = T
        self.K = K
        self.S = S
        self.sigma = sigma
        self.r = r
        self.N = N
        self.option_type = option_type
        self.option_nature = option_nature
        self.dt = self.T / self.N
        self.u = np.exp(self.sigma * np.sqrt(2 * self.dt))
        self.d = 1 / self.u
        self.m = 1
        self.p_u = ((np.exp(self.r * self.dt / 2) - np.exp(-self.sigma * np.sqrt(self.dt / 2))) /
                    (np.exp(self.sigma * np.sqrt(self.dt / 2)) - np.exp(-self.sigma * np.sqrt(self.dt / 2)))) ** 2
        self.p_d = ((np.exp(self.sigma * np.sqrt(self.dt / 2)) - np.exp(self.r * self.dt / 2)) /
                    (np.exp(self.sigma * np.sqrt(self.dt / 2)) - np.exp(-self.sigma * np.sqrt(self.dt / 2)))) ** 2
        self.p_m = 1 - self.p_u - self.p_d
        self.asset_tree = np.zeros((2 * self.N + 1, self.N + 1))
        self.option_tree = np.zeros_like(self.asset_tree)
    def calculate_price(self):
        self.asset_tree[self.N, 0] = self.S
        for i in range(1, self.N + 1):
            for j in range(-i, i + 1):
                self.asset_tree[self.N + j, i] = self.S * (self.u ** max(j, 0)) * (self.d ** max(-j, 0))
        if self.option_type == 'call':
            self.option_tree[:, self.N] = np.maximum(self.asset_tree[:, self.N] - self.K, 0)
        else:
            self.option_tree[:, self.N] = np.maximum(self.K - self.asset_tree[:, self.N], 0)
        for i in range(self.N - 1, -1, -1):
            for j in range(-i, i + 1):
                self.option_tree[self.N + j, i] = (self.p_u * self.option_tree[self.N + j + 1, i + 1] +
                                                   self.p_m * self.option_tree[self.N + j, i + 1] +
                                                   self.p_d * self.option_tree[self.N + j - 1, i + 1]) * np.exp(-self.r * self.dt)
                if self.option_nature.lower() == 'american':
                    if self.option_type == 'call':
                        self.option_tree[self.N + j, i] = max(self.option_tree[self.N + j, i], self.asset_tree[self.N + j, i] - self.K)
                    else:
                        self.option_tree[self.N + j, i] = max(self.option_tree[self.N + j, i], self.K - self.asset_tree[self.N + j, i])

        return self.option_tree[self.N, 0]

# --- Streamlit Interface ---
st.title("Pricing Options with Binomial & Trinomial Models")

model_choice = st.selectbox("Choose Model", ["Binomial", "Trinomial"])
option_type = st.selectbox("Option Type", ["call", "put"])
option_nature = st.selectbox("Option Nature", ["européenne",  "american"])

S = st.number_input("Asset Price (S)", value=100.0)
K = st.number_input("Strike Price (K)", value=100.0)
T = st.number_input("Maturity (T, in years)", value=1.0)
sigma = st.number_input("Volatility (sigma)", value=0.2)
r = st.number_input("Risk-free Rate (r)", value=0.05)
N = st.number_input("Number of Steps (N)", min_value=1, value=3, step=1)

if st.button("Calculate Option Price"):
    if model_choice == "Binomial":
        model = BinomialModel(T, K, S, sigma, r, N, option_type, option_nature)
    else:
        model = TrinomialModel(T, K, S, sigma, r, N, option_type, option_nature)
    
    price = model.calculate_price()
    st.success(f"Option Price: {price:.4f}")
    
    if model_choice == "Binomial":
        st.write("Asset Price Tree (Binomial):")
        st.write(model.price_tree)
        st.write("Option Price Tree (Binomial):")
        st.write(model.option_tree)
    else:
        st.write("Asset Price Tree (Trinomial):")
        st.write(model.asset_tree)
        st.write("Option Price Tree (Trinomial):")
        st.write(model.option_tree)
