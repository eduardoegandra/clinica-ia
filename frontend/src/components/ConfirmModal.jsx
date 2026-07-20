function ConfirmModal({ aberto, titulo, mensagem, textoConfirmar = 'Excluir', onConfirmar, onCancelar }) {
  if (!aberto) return null

  return (
    <div
      className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50"
      onClick={onCancelar}
    >
      <div
        className="bg-white rounded-xl p-6 w-full max-w-sm shadow-xl"
        onClick={(e) => e.stopPropagation()}
      >
        <h2 className="font-semibold text-slate-800 text-lg mb-2">{titulo}</h2>
        <p className="text-sm text-slate-600 mb-5">{mensagem}</p>

        <div className="flex gap-3 justify-end">
          <button
            onClick={onCancelar}
            className="bg-slate-100 text-slate-600 px-4 py-2 rounded-lg text-sm font-medium hover:bg-slate-200 transition-colors"
          >
            Cancelar
          </button>
          <button
            onClick={onConfirmar}
            className="bg-red-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-red-700 transition-colors"
          >
            {textoConfirmar}
          </button>
        </div>
      </div>
    </div>
  )
}

export default ConfirmModal