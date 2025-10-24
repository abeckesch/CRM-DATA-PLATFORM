import pandas as pd
from sqlalchemy import create_engine, inspect
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
import numpy as np

# --- 1. Load data ---
# Establish connection to the SQLite database
db_path = 'C:\\Users\\abeck\\OneDrive\\Desktop\\Dokumente\\Repos\\crmRepo\\backend\\test.db'
engine = create_engine(f'sqlite:///{db_path}')

# SQL query to load relevant data from the "leads" table
query = "SELECT name, domain, status FROM leads"

# Load data into a Pandas DataFrame
try:
    df = pd.read_sql(query, engine)
    print(f"Data loaded successfully. {len(df)} entries found.")
    if df.empty:
        print("The 'leads' database table is empty. Exiting script.")
        exit()
except Exception as e:
    print(f"Error loading data: {e}")
    exit()

# --- 2. Data preprocessing ---

# Remove missing values (if any)
df.dropna(inplace=True)

# Define features (X) and target variable (y)
X = df[['name', 'domain']]
y = df['status']

# Convert target variable (status) to numeric values (label encoding)
# e.g. 'new' -> 0, 'qualified' -> 1, 'lost' -> 2
label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)

# One-hot encode the target variable because this is a categorical classification
onehot_encoder = OneHotEncoder(sparse_output=False)
y_onehot = onehot_encoder.fit_transform(y_encoded.reshape(-1, 1))

# Convert text features (name, domain) to numeric vectors using TF-IDF
# TF-IDF is a good method to weight the importance of words in text
vectorizer = TfidfVectorizer(max_features=1000) # limit to the 1000 most important words

# Combine 'name' and 'domain' into a single text field for vectorization
X_text = X['name'] + ' ' + X['domain']
X_vectorized = vectorizer.fit_transform(X_text).toarray()

# Split data into training and test sets (80% training, 20% test)
X_train, X_test, y_train, y_test = train_test_split(
    X_vectorized, y_onehot, test_size=0.2, random_state=42, stratify=None
)

print(f"Training samples: {X_train.shape[0]}")
print(f"Test samples: {X_test.shape[0]}")
print(f"Number of features: {X_train.shape[1]}")
print(f"Number of classes: {y_train.shape[1]}")


# --- 3. Create neural network ---

# Define model architecture
model = Sequential([
    # Input layer: Dense layer with 128 neurons and ReLU activation
    # input_shape must match the number of features
    Dense(128, activation='relu', input_shape=(X_train.shape[1],)),
    Dropout(0.5), # Dropout layer to reduce overfitting
    
    # Hidden layer: Dense layer with 64 neurons
    Dense(64, activation='relu'),
    Dropout(0.5),
    
    # Output layer: Dense layer with number of neurons equal to number of classes
    # Softmax activation for probability distribution over classes
    Dense(y_train.shape[1], activation='softmax')
])

# Compile model
# 'categorical_crossentropy' as loss for multiclass classification
# 'adam' optimizer
# 'accuracy' as evaluation metric
model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# Print model summary
model.summary()


# --- 4. Train model ---
if 1:
    print("\n--- Training started ---")
    history = model.fit(
        X_train, y_train,
        epochs=20,          # number of epochs
        batch_size=16,      # batch size (samples per gradient update)
        validation_split=0.1, # 10% of the training data used for validation during training
        verbose=1           # show progress
    )
    print("--- Training finished ---\n")


# --- 5. Evaluate model ---

# Evaluate model on test data
loss, accuracy = model.evaluate(X_test, y_test, verbose=0)
print(f"Model accuracy on test data: {accuracy * 100:.2f}%")


# --- 6. Prediction for an example ---

# Create sample data
sample_data = ["Test Lead", "www.testdomain.com"]
sample_text = sample_data[0] + ' ' + sample_data[1]
sample_vectorized = vectorizer.transform([sample_text]).toarray()

# Make prediction
prediction = model.predict(sample_vectorized)
predicted_class_index = np.argmax(prediction, axis=1)[0]

# Convert index back to original class label
predicted_status = label_encoder.inverse_transform([predicted_class_index])[0]

print(f"\nSample prediction for '{sample_data[0]}':")
print(f"Predicted status: {predicted_status}")

