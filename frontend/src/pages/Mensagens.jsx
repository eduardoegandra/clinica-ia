import { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import api from '../services/api'

function Mensagens() {
  const [searchParams, setSearchParams] = useSearchParams()
  const conversaIdFiltro = searchParams.get('conversa_id') || ''

  const [mensagens, setMensagens] = useState([])
  const [carregando, setCarregando] = useState(true)

  async function carregarMensagens() {
    setCarregando(true)
    try {
      const params = conversaIdFiltro ? { conversa_id: conversaIdFiltro } : {}
      const resposta = await api.get('/mensagem/', { params })
      setMensagens(resposta.data)
    } catch (erro) {
      console.error(erro)
    } finally {
      setCarregando(false)
    }
  }

  useEffect(() => {
    // mesmo mecanismo usado nas outras paginas: evita a chamada duplicada
    // do React.StrictMode, e como fica atrelado ao ciclo normal do effect,
    // continua recarregando certinho quando o filtro (conversaIdFiltro)
    // muda de verdade, nao so na primeira montagem
    let ativo = true
    const timer = setTimeout(() => {
      if (ativo) carregarMensagens()
    }, 0)
    return () => {
      ativo = false
      clearTimeout(timer)
    }
  }, [conversaIdFiltro])

  function aplicarFiltro(valor) {
    if (valor) {
      setSearchParams({ conversa_id: valor })
    } else {
      setSearchParams({})
    }
  }

  function formatarData(dataIso) {
    return new Date(dataIso).toLocaleString('pt-BR')
  }

  const visualizandoConversaEspecifica = Boolean(conversaIdFiltro)

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <h1 className="text-2xl font-bold text-slate-800 mb-6">
        {visualizandoConversaEspecifica
          ? `Conversa #${conversaIdFiltro}`
          : 'Mensagens'}
      </h1>

      <div className="bg-white border border-slate-200 rounded-xl p-4 mb-6 flex items-center gap-3">
        <label className="text-sm text-slate-600 font-medium">
          Abrir conversa (ID):
        </label>
        <input
          type="number"
          value={conversaIdFiltro}
          onChange={(e) => aplicarFiltro(e.target.value)}
          placeholder="Todas"
          className="border border-slate-300 rounded-lg px-3 py-1.5 text-sm w-32 focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        {conversaIdFiltro && (
          <button
            onClick={() => aplicarFiltro('')}
            className="text-xs text-slate-400 hover:text-slate-600"
          >
            ← Ver todas as mensagens
          </button>
        )}
      </div>

      {carregando && <p className="text-slate-400 text-sm">Carregando...</p>}

      {!carregando && mensagens.length === 0 && (
        <p className="text-slate-400 text-sm">Nenhuma mensagem encontrada.</p>
      )}

      {visualizandoConversaEspecifica && mensagens.length > 0 && (
        <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-3">
          {mensagens.map((msg) => (
            <div
              key={msg.id}
              className={`flex ${
                msg.remetente === 'paciente' ? 'justify-end' : 'justify-start'
              }`}
            >
              <div
                className={`max-w-[75%] px-4 py-2 rounded-2xl text-sm whitespace-pre-wrap ${
                  msg.remetente === 'paciente'
                    ? 'bg-blue-600 text-white rounded-br-sm'
                    : 'bg-slate-100 text-slate-800 rounded-bl-sm'
                }`}
              >
                <p>{msg.texto}</p>
                <p
                  className={`text-[10px] mt-1 ${
                    msg.remetente === 'paciente' ? 'text-blue-100' : 'text-slate-400'
                  }`}
                >
                  {formatarData(msg.data_criacao)}
                </p>
              </div>
            </div>
          ))}
        </div>
      )}

      {!visualizandoConversaEspecifica && (
        <div className="space-y-2">
          {mensagens.map((msg) => (
            <div
              key={msg.id}
              className="bg-white border border-slate-200 rounded-xl p-4"
            >
              <div className="flex justify-between items-center mb-1">
                <button
                  onClick={() => aplicarFiltro(String(msg.conversa_id))}
                  className={`text-xs font-semibold px-2 py-0.5 rounded-full hover:opacity-75 transition-opacity ${
                    msg.remetente === 'paciente'
                      ? 'bg-blue-100 text-blue-700'
                      : 'bg-slate-100 text-slate-600'
                  }`}
                >
                  {msg.remetente} · conversa #{msg.conversa_id}
                </button>
                <span className="text-xs text-slate-400">
                  {formatarData(msg.data_criacao)}
                </span>
              </div>
              <p className="text-sm text-slate-700">{msg.texto}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default Mensagens