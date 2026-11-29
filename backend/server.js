
require("dotenv").config();

const express = require("express");
const cors = require("cors");

const connectDB = require("./config/db");
const authRoutes = require("./routes/authRoutes");
const invoiceRoutes = require("./routes/invoiceRoutes");
const mlRoutes = require("./ml/mlRoutes");

const app = express();

const PORT = process.env.PORT || 5000;

// Middleware
app.use(cors());
app.use(express.json({ limit: "1mb" }));
app.use(express.urlencoded({ extended: true }));

// Connect MongoDB
connectDB();

// Health check
app.get("/", (req, res) => {
    res.send("AI Invoice Backend is running!");
});

// API routes
app.use("/api/auth", authRoutes);
app.use("/api/invoices", invoiceRoutes);
app.use("/api/ml", mlRoutes);

// Start server
app.listen(PORT, "0.0.0.0", () => {
    console.log(`InvoiceAI backend running on port ${PORT}`);
});
