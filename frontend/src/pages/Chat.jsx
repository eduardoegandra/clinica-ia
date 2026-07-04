import { useState, useRef, useEffect } from 'react'
import api from '../services/api'

function Chat() {
  const [mensagens, setMensagens] = useState([])
  const [textoInput, setTextoInput] = useState('')
  const [conversaId, setConversaId] = useState(null)
  const [carregando, setCarregando] = useState(false)
  const fimDaListaRef = useRef(null)

  // sempre que uma mensagem nova entra, rola a tela pro final automaticamente
  useEffect(() => {
    fimDaListaRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [mensagens])

  async function enviarMensagem() {
    const texto = textoInput.trim()
    if (!texto || carregando) return

    // mostra a mensagem do paciente na tela imediatamente, sem esperar o backend
    setMensagens((anteriores) => [...anteriores, { remetente: 'paciente', texto }])
    setTextoInput('')
    setCarregando(true)

    try {
      const resposta = await api.post('/chat/', {
        mensagem: texto,
        conversa_id: conversaId,
      })

      // guarda o conversa_id retornado na primeira mensagem, pra manter
      // o contexto nas mensagens seguintes dessa mesma sessao
      setConversaId(resposta.data.conversa_id)

      setMensagens((anteriores) => [
        ...anteriores,
        { remetente: 'agente', texto: resposta.data.resposta },
      ])
    } catch (erro) {
      setMensagens((anteriores) => [
        ...anteriores,
        {
          remetente: 'agente',
          texto: 'Desculpe, tive um problema para responder agora. Tente novamente.',
        },
      ])
      console.error(erro)
    } finally {
      setCarregando(false)
    }
  }

  function aoPressionarTecla(evento) {
    if (evento.key === 'Enter' && !evento.shiftKey) {
      evento.preventDefault()
      enviarMensagem()
    }
  }

  return (
    <div className="flex flex-col h-[calc(100vh-73px)] max-w-3xl mx-auto">
      {/* area de mensagens */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        {mensagens.length === 0 && (
          <div className="text-center text-slate-400 mt-20">
            Envie uma mensagem para começar a conversar com o assistente da
            Clínica Vida Plena.
          </div>
        )}

        {mensagens.map((msg, indice) => (
          <div
            key={indice}
            className={`flex ${
              msg.remetente === 'paciente' ? 'justify-end' : 'justify-start'
            }`}
          >
            <div
              className={`max-w-[75%] px-4 py-2 rounded-2xl text-sm whitespace-pre-wrap ${
                msg.remetente === 'paciente'
                  ? 'bg-blue-600 text-white rounded-br-sm'
                  : 'bg-white text-slate-800 border border-slate-200 rounded-bl-sm'
              }`}
            >
              {msg.texto}
            </div>
          </div>
        ))}

        {carregando && (
          <div className="flex justify-start">
            <div className="bg-white border border-slate-200 rounded-2xl rounded-bl-sm px-4 py-2 text-sm text-slate-400">
              Digitando...
            </div>
          </div>
        )}

        <div ref={fimDaListaRef} />
      </div>

      {/* campo de envio */}
      <div className="border-t border-slate-200 bg-white p-4 flex gap-3">
        <textarea
          value={textoInput}
          onChange={(e) => setTextoInput(e.target.value)}
          onKeyDown={aoPressionarTecla}
          placeholder="Digite sua mensagem..."
          rows={1}
          className="flex-1 resize-none border border-slate-300 rounded-xl px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <button
          onClick={enviarMensagem}
          disabled={carregando || !textoInput.trim()}
          className="bg-blue-600 text-white px-5 py-2 rounded-xl text-sm font-medium hover:bg-blue-700 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
        >
          Enviar
        </button>
      </div>
    </div>
  )
}

export default Chat