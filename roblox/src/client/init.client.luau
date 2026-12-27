-- Demonstração: uma fileira de plantas inteiras e, atrás dela, os cartões das mesmas espécies virando para a câmera.
local Cartoes, Flora = require(script.Cartoes), require(script.Flora)
local FILA = {
	{ "Babacu_FrutosMaduros", "Babacu" }, { "Coqueiro_FrutosMaduros", "Coqueiro" }, { "Arariba_Adulto", "Arariba" },
	{ "Bananeira_FrutosMaduros", "Bananeira" }, { "Sumauma_Adulto", "Sumauma" }, { "Buriti_FrutosMaduros", "Buriti" },
}
local PASSO = 26
local function lugar(i, z) return Vector3.new((i - (#FILA + 1) / 2) * PASSO, 0, z) end

for i, f in FILA do
	Flora.nova(f[1], CFrame.new(lugar(i, 0))).Parent = workspace
	task.wait()
end
for i, nome in { "Heliconia_Grupo", "Junco_Grupo", "Vedelia_Grupo", "Aninga_Grupo", "XiqueXique_Adulta", "CapimDourado_Adulta" } do
	Flora.nova(nome, CFrame.new(lugar(i, 14))).Parent = workspace
end

Cartoes.iniciar(game:GetService("ReplicatedStorage"):WaitForChild("Flora"))
local vivos = {}
for i, f in FILA do vivos[i] = { serie = Cartoes.arvores[f[2]], pe = lugar(i, -60) } end
game:GetService("RunService").PreRender:Connect(function()
	local olho = workspace.CurrentCamera.CFrame.Position
	for _, v in vivos do
		local qual, giro = Cartoes.vista(v.serie, 0, olho.X - v.pe.X, olho.Z - v.pe.Z)
		local vista = v.serie.vistas[qual]
		if v.atual ~= vista then
			if v.atual then v.atual.parte.Parent = nil end
			v.atual = vista
			vista.parte.Parent = workspace
		end
		vista.parte.CFrame = CFrame.new(v.pe) * CFrame.Angles(0, giro, 0) * CFrame.new(vista.centro)
	end
end)
