"use client";

import { useState } from "react";
import { Send, Bot, User, Settings2, ShieldQuestion, Hammer, Cpu } from "lucide-react";

export default function Home() {
    const [messages, setMessages] = useState<{ role: string; content: string }[]>([
        { role: "assistant", content: "Saludos. Soy Vortex. ¿En qué proyecto del estudio vamos a trabajar hoy?" }
    ]);
    const [input, setInput] = useState("");
    const [agent, setAgent] = useState("auto");
    const [loading, setLoading] = useState(false);

    const sendMessage = async () => {
        if (!input.trim()) return;

        const userMsg = input;
        setMessages((prev) => [...prev, { role: "user", content: userMsg }]);
        setInput("");
        setLoading(true);

        try {
            const res = await fetch("http://localhost:8000/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${process.env.NEXT_PUBLIC_VORTEX_TOKEN ?? ""}`,
                },
                body: JSON.stringify({
                    message: userMsg,
                    session_id: "indie-studio-1",
                    target_agent: agent
                }),
            });

            if (!res.ok) throw new Error("Error en la conexión con Vortex Core");

            const data = await res.json();
            setMessages((prev) => [...prev, { role: "assistant", content: data.response }]);
        } catch (error) {
            console.error(error);
            setMessages((prev) => [...prev, { role: "assistant", content: "Error de conexión con el backend local." }]);
        } finally {
            setLoading(false);
        }
    };

    const currentIcon = () => {
        switch (agent) {
            case "architect": return <Hammer className="w-5 h-5 text-blue-400" />;
            case "reviewer": return <ShieldQuestion className="w-5 h-5 text-green-400" />;
            case "general": return <Bot className="w-5 h-5 text-purple-400" />;
            default: return <Cpu className="w-5 h-5 text-gray-300" />;
        }
    };

    return (
        <main className="flex h-screen bg-vortex-dark text-vortex-text overflow-hidden">
            {/* Sidebar Menu */}
            <aside className="w-64 glass-panel border-r border-slate-700/50 hidden md:flex flex-col">
                <div className="p-5 flex items-center gap-3 border-b border-slate-700/50">
                    <div className="bg-blue-600 p-2 rounded-lg">
                        <Cpu className="w-6 h-6 text-white" />
                    </div>
                    <h1 className="font-bold text-xl tracking-wide">Vortex Core</h1>
                </div>

                <div className="p-4 flex-1">
                    <h2 className="text-xs uppercase text-slate-400 font-semibold mb-3 tracking-wider">Configuración de Agente</h2>
                    <div className="space-y-2">
                        <label className="text-sm font-medium text-slate-300 block mb-1">Modelo Activo</label>
                        <div className="relative">
                            <select
                                title="Seleccionar Agente"
                                value={agent}
                                onChange={(e) => setAgent(e.target.value)}
                                className="w-full bg-slate-800/80 border border-slate-600 rounded-md py-2 px-3 text-sm appearance-none outline-none focus:ring-2 focus:ring-blue-500 transition-all font-medium"
                            >
                                <option value="auto">Auto-Router (Recomendado)</option>
                                <option value="architect">Vortex Arquitecto</option>
                                <option value="reviewer">Vortex Revisor QA</option>
                                <option value="general">Vortex General</option>
                            </select>
                            <Settings2 className="w-4 h-4 absolute right-3 top-2.5 text-slate-400 pointer-events-none" />
                        </div>

                        <div className="mt-6 bg-slate-800/40 p-3 rounded-lg border border-slate-700/30">
                            <div className="flex items-center gap-2 mb-2">
                                {currentIcon()}
                                <span className="text-sm font-medium">Modo: {agent === 'auto' ? 'Supervisor' : agent}</span>
                            </div>
                            <p className="text-xs text-slate-400 leading-relaxed">
                                {agent === 'auto' && 'Vortex analizará tu prompt y elegirá al mejor agente para la tarea.'}
                                {agent === 'architect' && 'Especialista en diseño de sistemas, cloud y stack tecnológico.'}
                                {agent === 'reviewer' && 'Analista estricto enfocado en seguridad, rendimiento y buenas prácticas.'}
                                {agent === 'general' && 'Asistente base potenciado por Gemini Enterprise.'}
                            </p>
                        </div>
                    </div>
                </div>
            </aside>

            {/* Main Chat Area */}
            <div className="flex-1 flex flex-col relative">
                <header className="h-16 border-b border-slate-700/50 glass-panel flex items-center px-6 md:px-8 justify-between z-10">
                    <h2 className="font-semibold text-lg flex items-center gap-2">
                        {currentIcon()}
                        Conversación Activa
                    </h2>
                    <div className="flex items-center gap-2 text-xs font-semibold bg-emerald-500/20 text-emerald-400 px-3 py-1 rounded-full border border-emerald-500/30">
                        <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                        Gemini Enterprise
                    </div>
                </header>

                <div className="flex-1 overflow-y-auto p-4 md:p-8 custom-scrollbar space-y-6">
                    {messages.map((msg, i) => (
                        <div key={i} className={`flex gap-4 max-w-4xl mx-auto ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>

                            {msg.role === 'assistant' && (
                                <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-600 to-indigo-700 flex items-center justify-center shrink-0 shadow-lg shadow-blue-900/20">
                                    <Bot className="w-6 h-6 text-white" />
                                </div>
                            )}

                            <div className={`px-5 py-3.5 rounded-2xl max-w-[80%] text-sm leading-relaxed ${msg.role === 'user'
                                    ? 'bg-blue-600 text-white rounded-tr-sm shadow-md'
                                    : 'glass-panel text-slate-200 rounded-tl-sm shadow-md'
                                }`}>
                                {msg.content}
                            </div>

                            {msg.role === 'user' && (
                                <div className="w-10 h-10 rounded-xl bg-slate-700 flex items-center justify-center shrink-0 border border-slate-600">
                                    <User className="w-5 h-5 text-slate-300" />
                                </div>
                            )}
                        </div>
                    ))}
                    {loading && (
                        <div className="flex gap-4 max-w-4xl mx-auto">
                            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-600 to-indigo-700 flex items-center justify-center shrink-0">
                                <Bot className="w-6 h-6 text-white animate-pulse" />
                            </div>
                            <div className="px-5 py-4 rounded-2xl glass-panel rounded-tl-sm flex items-center gap-2">
                                <div className="w-2 h-2 rounded-full bg-blue-400 animate-bounce"></div>
                                <div className="w-2 h-2 rounded-full bg-blue-400 animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                                <div className="w-2 h-2 rounded-full bg-blue-400 animate-bounce" style={{ animationDelay: '0.4s' }}></div>
                            </div>
                        </div>
                    )}
                </div>

                <div className="p-4 md:p-6 glass-panel border-t border-slate-700/50 mt-auto">
                    <div className="max-w-4xl mx-auto relative flex items-center">
                        <input
                            type="text"
                            value={input}
                            onChange={(e) => setInput(e.target.value)}
                            onKeyDown={(e) => e.key === "Enter" && sendMessage()}
                            placeholder={`Enviar mensaje a Vortex ${agent === 'auto' ? 'Pipeline' : agent}...`}
                            className="w-full bg-slate-800/80 border border-slate-600 focus:border-blue-500 rounded-xl pl-5 pr-14 py-4 outline-none text-white placeholder-slate-400 shadow-inner transition-colors"
                        />
                        <button
                            onClick={sendMessage}
                            disabled={loading || !input.trim()}
                            className="absolute right-2 top-1/2 -translate-y-1/2 p-2.5 bg-blue-600 hover:bg-blue-500 disabled:bg-slate-700 disabled:text-slate-500 rounded-lg text-white transition-colors"
                            title="Ir"
                        >
                            <Send className="w-5 h-5" />
                        </button>
                    </div>
                    <p className="text-center text-xs text-slate-500 mt-3 font-medium">
                        Entorno Asegurado • Lattix Workspace • Gemini Enterprise Model
                    </p>
                </div>
            </div>
        </main>
    );
}
