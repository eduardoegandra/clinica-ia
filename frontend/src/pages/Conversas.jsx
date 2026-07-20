import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'
import ConfirmModal from '../components/ConfirmModal'

function Conversas() {
  const [conversas, setConversas] = useState([])
  const [carregando, setCarregando] = useState(true)
  const [criando, setCriando] = useState(false)
  const [idParaExcluir, setIdParaExcluir] = useState(null)

  async function carregarConversas() {
    setCarregando(true)
    try {
      const resposta = await api.get('/conversa/')
      setConversas(resposta.data)
    } catch (erro) {
      console.error(erro)
    } finally {
      setCarregando(false)
    }
  }

  useEffect(() => {
    let ativo = true
    const timer = setTimeout(() => {
      if (ativo) carregarConversas()
    }, 0)
    return () => {
      ativo = false
      clearTimeout(timer)
    }
  }, [])

  async function criarConversa() {
    setCriando(true)
    try {
      await api.post('/conversa/')
      await carregarConversas()
    } catch (erro) {
      alert('Não foi possível criar a conversa.')
      console.error(erro)
    } finally {
      setCriando(false)
    }
  }

  function pedirConfirmacaoExclusao(id) {
    setIdParaExcluir(id)
  }

  async function confirmarExclusao() {
    try {
      await api.delete(`/conversa/${idParaExcluir}`)
      await carregarConversas()
    } catch (erro) {
      alert('Não foi possível excluir. Tente novamente.')
      console.error(erro)
    } finally {
      setIdParaExcluir(null)
    }
  }

  function formatarData(dataIso) {
    return new Date(dataIso).toLocaleString('pt-BR')
  }

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold text-slate-800">Conversas</h1>
        <button
          onClick={criarConversa}
          disabled={criando}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-40 transition-colors"
        >
          + Nova conversa
        </button>
      </div>

      {carregando && <p className="text-slate-400 text-sm">Carregando...</p>}

      {!carregando && conversas.length === 0 && (
        <p className="text-slate-400 text-sm">Nenhuma conversa cadastrada ainda.</p>
      )}

      <div className="space-y-3">
        {conversas.map((conversa) => (
          <div
            key={conversa.id}
            className="bg-white border border-slate-200 rounded-xl p-4 flex justify-between items-center"
          >
            <div>
              <span className="font-semibold text-slate-800">
                Conversa #{conversa.id}
              </span>
              <p className="text-xs text-slate-400">
                Criada em {formatarData(conversa.data_criacao)}
              </p>
            </div>
            <div className="flex gap-4 items-center">
              <Link
                to={`/mensagens?conversa_id=${conversa.id}`}
                className="text-blue-600 text-sm font-medium hover:underline"
              >
                Ver mensagens
              </Link>
              <button
                onClick={() => pedirConfirmacaoExclusao(conversa.id)}
                className="text-red-500 text-sm font-medium hover:underline"
              >
                Excluir
              </button>
            </div>
          </div>
        ))}
      </div>

      <ConfirmModal
        aberto={idParaExcluir !== null}
        titulo="Excluir conversa"
        mensagem="Tem certeza? Isso vai excluir também todas as mensagens e agendamentos dessa conversa. Essa ação não pode ser desfeita."
        onConfirmar={confirmarExclusao}
        onCancelar={() => setIdParaExcluir(null)}
      />
    </div>
  )
}

export default Conversas