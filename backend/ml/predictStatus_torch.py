import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.feature_extraction.text import TfidfVectorizer
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from typing import Tuple, List

class LeadDataset(Dataset):
    def __init__(self, X: np.ndarray, y: np.ndarray):
        self.X = torch.FloatTensor(X)
        self.y = torch.LongTensor(y)
    
    def __len__(self) -> int:
        return len(self.X)
    
    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, torch.Tensor]:
        return self.X[idx], self.y[idx]

class AttentionLayer(nn.Module):
    def __init__(self, hidden_dim: int):
        super().__init__()
        self.attention = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, 1)
        )
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        attention_weights = torch.softmax(self.attention(x), dim=1)
        return torch.sum(attention_weights * x, dim=1)

class LeadClassifier(nn.Module):
    def __init__(self, input_dim: int, hidden_dim: int, num_classes: int, num_layers: int = 2):
        super().__init__()
        
        # LSTM layer for sequential processing
        self.lstm = nn.LSTM(
            input_size=input_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=True
        )
        
        # Attention Layer
        self.attention = AttentionLayer(hidden_dim * 2)  # *2 due to bidirectional
        
        # Fully Connected Layers
        self.fc1 = nn.Linear(hidden_dim * 2, hidden_dim)
        self.fc2 = nn.Linear(hidden_dim, num_classes)
        
        # Dropout for regularization
        self.dropout = nn.Dropout(0.5)
        
        # Activation
        self.relu = nn.ReLU()
        
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # Reshape input for LSTM (batch_size, sequence_length, input_dim)
        x = x.unsqueeze(1)
        
        # LSTM
        lstm_out, _ = self.lstm(x)
        
        # Attention
        attended = self.attention(lstm_out)
        
        # Fully Connected Layers
        x = self.relu(self.fc1(attended))
        x = self.dropout(x)
        x = self.fc2(x)
        
        return x

def train_model(
    model: nn.Module,
    train_loader: DataLoader,
    val_loader: DataLoader,
    criterion: nn.Module,
    optimizer: optim.Optimizer,
    num_epochs: int,
    device: torch.device
) -> List[float]:
    model = model.to(device)
    history = []
    
    for epoch in range(num_epochs):
        model.train()
        total_loss = 0
        correct = 0
        total = 0
        
        for inputs, labels in train_loader:
            inputs, labels = inputs.to(device), labels.to(device)
            
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs, labels)
            
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
        
        # Validation
        model.eval()
        val_loss = 0
        val_correct = 0
        val_total = 0
        
        with torch.no_grad():
            for inputs, labels in val_loader:
                inputs, labels = inputs.to(device), labels.to(device)
                outputs = model(inputs)
                loss = criterion(outputs, labels)
                
                val_loss += loss.item()
                _, predicted = torch.max(outputs.data, 1)
                val_total += labels.size(0)
                val_correct += (predicted == labels).sum().item()
        
        train_acc = 100 * correct / total
        val_acc = 100 * val_correct / val_total
        
        print(f'Epoch [{epoch+1}/{num_epochs}]')
        print(f'Training Loss: {total_loss/len(train_loader):.4f}, Acc: {train_acc:.2f}%')
        print(f'Validation Loss: {val_loss/len(val_loader):.4f}, Acc: {val_acc:.2f}%')
        print('-' * 60)
        
        history.append(val_acc)
    
    return history

def main():
    # Check CUDA availability
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    # --- 1. Load data ---
    db_path = 'C:\\Users\\abeck\\OneDrive\\Desktop\\Dokumente\\Repos\\crmRepo\\backend\\test.db'
    engine = create_engine(f'sqlite:///{db_path}')
    query = "SELECT name, domain, status FROM leads"
    
    try:
        df = pd.read_sql(query, engine)
        print(f"Data loaded successfully. {len(df)} entries found.")
        if df.empty:
            print("The 'leads' database table is empty.")
            return
    except Exception as e:
        print(f"Error loading data: {e}")
        return
    
    # --- 2. Data preprocessing ---
    df.dropna(inplace=True)
    X = df[['name', 'domain']]
    y = df['status']
    
    # Label Encoding
    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y)
    
    # TF-IDF vectorization
    vectorizer = TfidfVectorizer(max_features=1000)
    X_text = X['name'] + ' ' + X['domain']
    X_vectorized = vectorizer.fit_transform(X_text).toarray()
    
    # Train-Test Split
    X_train, X_test, y_train, y_test = train_test_split(
        X_vectorized, y_encoded, test_size=0.2, random_state=42
    )
    
    # Create PyTorch datasets
    train_dataset = LeadDataset(X_train, y_train)
    test_dataset = LeadDataset(X_test, y_test)
    
    # DataLoader for batch processing
    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=32, shuffle=False)
    
    # --- 3. Create model ---
    input_dim = X_train.shape[1]
    hidden_dim = 128
    num_classes = len(label_encoder.classes_)
    
    model = LeadClassifier(input_dim, hidden_dim, num_classes)
    
    # Loss and optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.AdamW(model.parameters(), lr=0.001, weight_decay=0.01)
    
    # --- 4. Training ---
    print("\n--- Training started ---")
    history = train_model(
        model=model,
        train_loader=train_loader,
        val_loader=test_loader,
        criterion=criterion,
        optimizer=optimizer,
        num_epochs=20,
        device=device
    )
    print("--- Training finished ---\n")
    
    # --- 5. Evaluate model ---
    model.eval()
    correct = 0
    total = 0
    
    with torch.no_grad():
        for inputs, labels in test_loader:
            inputs, labels = inputs.to(device), labels.to(device)
            outputs = model(inputs)
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
    
    print(f'Model accuracy on test data: {100 * correct / total:.2f}%')
    
    # --- 6. Sample prediction ---
    sample_data = ["Test Lead", "www.testdomain.com"]
    sample_text = sample_data[0] + ' ' + sample_data[1]
    sample_vectorized = vectorizer.transform([sample_text]).toarray()
    
    model.eval()
    with torch.no_grad():
        sample_tensor = torch.FloatTensor(sample_vectorized).to(device)
        output = model(sample_tensor)
        predicted_class = torch.argmax(output).item()
        predicted_status = label_encoder.inverse_transform([predicted_class])[0]
    
    print(f"\nSample prediction for '{sample_data[0]}':")
    print(f"Predicted status: {predicted_status}")

if __name__ == "__main__":
    main()