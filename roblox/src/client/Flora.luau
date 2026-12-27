-- Planta pronta para pôr na cena. O molde de cada nome é montado uma vez; as outras são cópias que dividem a mesma malha e textura.
local http = game:GetService("HttpService")
local Malha, Superficie = require(script.Parent.Malha), require(script.Parent.Superficie)
local pasta = game:GetService("ReplicatedStorage"):WaitForChild("Flora")
local M = { catalogo = http:JSONDecode(pasta:WaitForChild("Catalogo").Value) }
local moldes, texturas = {}, {}

local function molde(nome)
	if not moldes[nome] then
		local dados = assert(M.catalogo[nome], `Planta fora do catálogo: {nome}`)
		local cor = texturas[dados.textura]
		if not cor then
			cor = Superficie.ler(pasta:WaitForChild(dados.textura).Value, 1024, 1024)
			texturas[dados.textura] = cor
		end
		local parte, centro = Malha.montar(pasta:WaitForChild(nome).Value)
		parte.Name, parte.Material = nome, Enum.Material.Sand
		Superficie.nova(cor).Parent = parte
		moldes[nome] = { parte = parte, centro = centro }
	end
	return moldes[nome]
end
-- `pe`: CFrame do pé da planta. Pode esperar na primeira vez de cada nome.
function M.nova(nome, pe, escala)
	local m, e = molde(nome), escala or 1
	local parte = m.parte:Clone()
	parte.Size *= e
	parte.CFrame = pe * CFrame.new(m.centro * e)
	return parte
end
return M
