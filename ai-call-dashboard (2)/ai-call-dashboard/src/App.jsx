import React, { useState } from 'react';

export default function App() {
  const [agentId, setAgentId] = useState('');
  const [systemPrompt, setSystemPrompt] = useState('');
  const [userContext, setUserContext] = useState('');
  const [status, setStatus] = useState('READY');

  const handleSubmit = async () => {
    try {
      setStatus('SAVING...');
      const response = await fetch('http://localhost:3002/api/v1/context', {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'X-API-Key': 'development_api_key_123'
        },
        body: JSON.stringify({ 
          user_id: 'user_hackathon',
          persona_name: agentId, 
          system_instruction: systemPrompt, 
          user_context: userContext 
        }),
      });
      if (response.ok) setStatus('SAVED SUCCESSFULLY');
      else setStatus('ERROR');
    } catch (e) {
      setStatus('SERVER ERROR');
    }
  };

  return (
    <div style={{ backgroundColor: '#000', color: '#fff', minHeight: '100vh', padding: '20px', fontFamily: 'sans-serif' }}>
      <div style={{ maxWidth: '500px', margin: 'auto', border: '1px solid #22d3ee', padding: '20px', borderRadius: '15px' }}>
        <h1 style={{ color: '#22d3ee' }}>Agent Config</h1>
        
        <div style={{ marginBottom: '15px' }}>
          <label>Agent Name</label><br/>
          <input 
            style={{ width: '100%', padding: '10px', marginTop: '5px', borderRadius: '5px' }}
            value={agentId} 
            onChange={(e) => setAgentId(e.target.value)} 
          />
        </div>

        <div style={{ marginBottom: '15px' }}>
          <label>Instructions</label><br/>
          <textarea 
            style={{ width: '100%', padding: '10px', marginTop: '5px', borderRadius: '5px' }}
            rows="4"
            value={systemPrompt} 
            onChange={(e) => setSystemPrompt(e.target.value)} 
          />
        </div>

        <div style={{ marginBottom: '15px' }}>
          <label>Context</label><br/>
          <textarea 
            style={{ width: '100%', padding: '10px', marginTop: '5px', borderRadius: '5px' }}
            rows="4"
            value={userContext} 
            onChange={(e) => setUserContext(e.target.value)} 
          />
        </div>

        <button 
          onClick={handleSubmit}
          style={{ width: '100%', padding: '12px', backgroundColor: '#22d3ee', border: 'none', borderRadius: '10px', fontWeight: 'bold', cursor: 'pointer' }}
        >
          Save Configuration
        </button>
        
        <p style={{ marginTop: '10px', color: '#888' }}>Status: {status}</p>
      </div>
    </div>
  );
}
