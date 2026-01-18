import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
  CreditCard,
  TrendingUp,
  Zap,
  PieChart as PieIcon,
  LayoutDashboard,
  ShieldCheck,
  User,
  MessageSquare,
  Send,
  Upload,
  Plus,
  Trash2,
  X
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell
} from 'recharts';
import { motion, AnimatePresence } from 'framer-motion';

const API_BASE = "http://localhost:8000/api";

function App() {
  const [cards, setCards] = useState([]);
  const [spending, setSpending] = useState([]);
  const [milestones, setMilestones] = useState([]);
  const [optimizer, setOptimizer] = useState({ amount: "", category: "Shopping", result: null });
  const [chat, setChat] = useState({ query: "", history: [], loading: false });
  const [showAddCard, setShowAddCard] = useState(false);
  const [newCard, setNewCard] = useState({ name: "", issuer: "", limit: "", rate: "" });
  const [upload, setUpload] = useState({ cardId: null, loading: false });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const cardsRes = await axios.get(`${API_BASE}/cards`);
      const spendingRes = await axios.get(`${API_BASE}/spending`);
      const milestonesRes = await axios.get(`${API_BASE}/milestones`);

      setCards(cardsRes.data);
      setMilestones(milestonesRes.data);

      const spendingData = Object.entries(spendingRes.data).map(([name, value]) => ({ name, value }));
      setSpending(spendingData);
    } catch (err) {
      console.error("Error fetching data:", err);
    }
  };

  const handleAddCard = async (e) => {
    e.preventDefault();
    try {
      await axios.post(`${API_BASE}/cards`, newCard);
      setNewCard({ name: "", issuer: "", limit: "", rate: "" });
      setShowAddCard(false);
      fetchData();
    } catch (err) {
      console.error("Error adding card:", err);
    }
  };

  const handleDeleteCard = async (id) => {
    if (!window.confirm("Are you sure you want to remove this card?")) return;
    try {
      await axios.delete(`${API_BASE}/cards/${id}`);
      fetchData();
    } catch (err) {
      console.error("Error deleting card:", err);
    }
  };

  const handleUpload = async (e, cardId) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);
    formData.append('card_id', cardId);

    setUpload({ cardId, loading: true });
    try {
      await axios.post(`${API_BASE}/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        params: { card_id: cardId }
      });
      alert(`Statement for card ${cardId} uploaded successfully!`);
      fetchData();
    } catch (err) {
      console.error("Upload error:", err);
      alert("Failed to upload statement.");
    } finally {
      setUpload({ cardId: null, loading: false });
    }
  };

  const handleOptimize = async () => {
    try {
      const res = await axios.get(`${API_BASE}/optimize`, {
        params: { amount: optimizer.amount, category: optimizer.category }
      });
      setOptimizer({ ...optimizer, result: res.data });
    } catch (err) {
      console.error("Optimization error:", err);
    }
  };

  const handleChat = async () => {
    if (!chat.query) return;
    const newHistory = [...chat.history, { role: 'user', text: chat.query }];
    setChat({ ...chat, history: newHistory, query: "", loading: true });

    try {
      const res = await axios.post(`${API_BASE}/chat`, { query: chat.query });
      setChat(prev => ({
        ...prev,
        history: [...prev.history, { role: 'agent', text: res.data.response }],
        loading: false
      }));
      // If the prompt was about adding/removing cards, refresh data
      if (chat.query.toLowerCase().includes("add") || chat.query.toLowerCase().includes("remove") || chat.query.toLowerCase().includes("delete")) {
        fetchData();
      }
    } catch (err) {
      console.error("Chat error:", err);
      setChat(prev => ({ ...prev, loading: false }));
    }
  };

  const COLORS = ['#00f2fe', '#4facfe', '#70e1f5', '#ffd194', '#f6d365'];

  return (
    <div className="dashboard-container">
      <header className="header">
        <div className="logo">CardStack <span style={{ fontSize: '0.8rem', opacity: 0.6 }}>v1.0</span></div>
        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
          <div className="glass-card" style={{ padding: '0.5rem 1rem', display: 'flex', gap: '0.5rem', borderRadius: '50px' }}>
            <ShieldCheck size={20} color="#00f2fe" />
            <span style={{ fontSize: '0.9rem' }}>Local & Secure</span>
          </div>
          <User size={32} style={{ opacity: 0.8 }} />
        </div>
      </header>

      <div className="grid">
        {/* Portfolio Overview */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="glass-card"
        >
          <div className="stat-header" style={{ justifyContent: 'space-between' }}>
            <div style={{ display: 'flex', gap: '0.8rem', alignItems: 'center' }}>
              <CreditCard size={24} />
              <h2>Your Portfolio</h2>
            </div>
            <button className="icon-btn" onClick={() => setShowAddCard(!showAddCard)}>
              {showAddCard ? <X size={20} /> : <Plus size={20} />}
            </button>
          </div>

          <AnimatePresence>
            {showAddCard && (
              <motion.form
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: 'auto', opacity: 1 }}
                exit={{ height: 0, opacity: 0 }}
                onSubmit={handleAddCard}
                className="add-card-form"
                style={{ padding: '1rem', background: 'rgba(255,255,255,0.05)', borderRadius: '16px', marginBottom: '1rem', display: 'flex', flexDirection: 'column', gap: '0.8rem', overflow: 'hidden' }}
              >
                <input required placeholder="Card Name (e.g. Axis Atlas)" value={newCard.name} onChange={e => setNewCard({ ...newCard, name: e.target.value })} />
                <input required placeholder="Issuer (e.g. Axis Bank)" value={newCard.issuer} onChange={e => setNewCard({ ...newCard, issuer: e.target.value })} />
                <div style={{ display: 'flex', gap: '0.5rem' }}>
                  <input required type="number" placeholder="Limit" value={newCard.limit} onChange={e => setNewCard({ ...newCard, limit: e.target.value })} />
                  <input required type="number" step="0.1" placeholder="Reward %" value={newCard.rate} onChange={e => setNewCard({ ...newCard, rate: e.target.value })} />
                </div>
                <button type="submit" style={{ width: '100%', background: 'var(--primary)' }}>Save Card</button>
              </motion.form>
            )}
          </AnimatePresence>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {cards.map(card => (
              <div key={card.id} className="card-item" style={{ padding: '1rem', background: 'rgba(255,255,255,0.03)', borderRadius: '16px', border: '1px solid rgba(255,255,255,0.05)', position: 'relative' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ fontWeight: 600 }}>{card.name}</span>
                  <div style={{ display: 'flex', gap: '0.8rem', alignItems: 'center' }}>
                    <span style={{ color: '#00f2fe', fontSize: '0.9rem' }}>{card.rate}%</span>
                    <button onClick={() => handleDeleteCard(card.id)} style={{ padding: 0, background: 'none', color: 'rgba(255,255,255,0.3)', hover: { color: '#ff4b2b' } }}>
                      <Trash2 size={16} />
                    </button>
                  </div>
                </div>
                <div style={{ fontSize: '0.8rem', opacity: 0.6, marginTop: '0.2rem' }}>{card.issuer} • Limit: ₹{card.limit?.toLocaleString()}</div>

                <div style={{ marginTop: '0.8rem', display: 'flex', gap: '0.5rem' }}>
                  <label className="upload-btn">
                    {upload.cardId === card.id ? 'Uploading...' : 'Upload Statement'}
                    <input type="file" accept=".pdf,.csv" onChange={(e) => handleUpload(e, card.id)} style={{ display: 'none' }} />
                  </label>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Spending Analysis */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="glass-card"
        >
          <div className="stat-header">
            <TrendingUp size={24} />
            <h2>Spending Breakdown</h2>
          </div>
          <div style={{ height: '250px' }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={spending}>
                <XAxis dataKey="name" stroke="#a0a0a0" fontSize={12} />
                <Tooltip
                  contentStyle={{ background: '#1a1a1a', border: '1px solid var(--glass-border)', borderRadius: '12px' }}
                />
                <Bar dataKey="value" radius={[5, 5, 0, 0]}>
                  {spending.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </motion.div>

        {/* Reward Optimizer */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="glass-card"
        >
          <div className="stat-header">
            <Zap size={24} />
            <h2>Optimize Purchase</h2>
          </div>
          <input
            type="number"
            placeholder="Enter Amount (₹)"
            value={optimizer.amount}
            onChange={(e) => setOptimizer({ ...optimizer, amount: e.target.value })}
          />
          <select
            value={optimizer.category}
            onChange={(e) => setOptimizer({ ...optimizer, category: e.target.value })}
          >
            <option>Shopping</option>
            <option>Dining</option>
            <option>Travel</option>
            <option>Groceries</option>
          </select>
          <button onClick={handleOptimize} style={{ width: '100%', marginTop: '0.5rem' }}>Calculate Best Card</button>

          {optimizer.result && (
            <motion.div
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              style={{ marginTop: '2rem', padding: '1.5rem', background: 'rgba(0, 242, 254, 0.05)', borderRadius: '20px', border: '1px dashed #00f2fe' }}
            >
              <div style={{ fontSize: '0.8rem', textTransform: 'uppercase', color: '#00f2fe', marginBottom: '0.5rem' }}>Recommended Card</div>
              <div style={{ fontSize: '1.4rem', fontWeight: 700 }}>{optimizer.result.card_name}</div>
              <div style={{ fontSize: '2rem', fontWeight: 800, marginTop: '0.5rem' }}>{optimizer.result.rate}% <span style={{ fontSize: '1rem', fontWeight: 400 }}>Value</span></div>
              <div style={{ fontSize: '0.9rem', opacity: 0.7, marginTop: '1rem' }}>{optimizer.result.reasoning}</div>
            </motion.div>
          )}
        </motion.div>

        {/* Milestone Tracker */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="glass-card"
        >
          <div className="stat-header">
            <LayoutDashboard size={24} />
            <h2>Milestones</h2>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', overflowY: 'auto' }}>
            {milestones.length > 0 ? milestones.map((m, idx) => (
              <div key={idx}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                  <span style={{ fontSize: '0.85rem', fontWeight: 500 }}>{m.card_name}: {m.desc}</span>
                  <span style={{ fontSize: '0.75rem', opacity: 0.6 }}>{m.progress.toFixed(0)}%</span>
                </div>
                <div className="progress-bar">
                  <div className="progress-fill" style={{ width: `${m.progress}%` }}></div>
                </div>
                <div style={{ fontSize: '0.7rem', marginTop: '0.4rem', opacity: 0.5 }}>₹{m.remaining.toLocaleString()} remaining</div>
              </div>
            )) : <div style={{ opacity: 0.3, textAlign: 'center' }}>No active milestones.</div>}
          </div>
        </motion.div>

        {/* AI Agent Chat */}
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.4 }}
          className="glass-card"
          style={{ gridColumn: 'span 2', display: 'flex', flexDirection: 'column', height: '420px' }}
        >
          <div className="stat-header">
            <MessageSquare size={24} />
            <h2>Gemini Portfolio AI</h2>
          </div>
          <div style={{ flex: 1, overflowY: 'auto', marginBottom: '1rem', padding: '0.5rem' }}>
            {chat.history.map((msg, i) => (
              <div key={i} style={{
                marginBottom: '1rem',
                textAlign: msg.role === 'user' ? 'right' : 'left',
                display: 'flex',
                flexDirection: 'column',
                alignItems: msg.role === 'user' ? 'flex-end' : 'flex-start'
              }}>
                <div style={{
                  padding: '0.8rem 1.2rem',
                  borderRadius: '16px',
                  maxWidth: '85%',
                  background: msg.role === 'user' ? '#00f2fe15' : 'rgba(255,255,255,0.05)',
                  border: msg.role === 'user' ? '1px solid #00f2fe33' : '1px solid rgba(255,255,255,0.1)',
                  whiteSpace: 'pre-wrap',
                  fontSize: '0.85rem',
                  lineHeight: '1.4'
                }}>
                  {msg.text}
                </div>
              </div>
            ))}
            {chat.loading && <div style={{ fontSize: '0.8rem', opacity: 0.5, marginLeft: '0.5rem' }}>Gemini is thinking...</div>}
            {chat.history.length === 0 && <div style={{ opacity: 0.3, textAlign: 'center', marginTop: '3rem' }}>I can manage your cards, analyze spending, and optimize your rewards.</div>}
          </div>
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <input
              type="text"
              placeholder="Ask Gemini to add a card or optimize a spend..."
              value={chat.query}
              style={{ marginBottom: 0 }}
              onChange={(e) => setChat({ ...chat, query: e.target.value })}
              onKeyPress={(e) => e.key === 'Enter' && handleChat()}
            />
            <button onClick={handleChat} disabled={chat.loading}>
              <Send size={20} />
            </button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}

export default App;
