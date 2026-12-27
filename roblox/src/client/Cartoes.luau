-- Cartões de longe: um cartão recortado por espécie e por rumo, assado em roblox/cartoes.mjs.
-- A normal vem junto, então o sol ilumina o cartão como iluminaria a copa.
local asset, http = game:GetService("AssetService"), game:GetService("HttpService")
local Superficie = require(script.Parent.Superficie)
local V = Vector3.new
local K = { arvores = {}, rasteiras = {} }

-- Seis faixas com largura própria. O cartão olha para -Z e tem o pé da planta na origem.
local function malha(m, vista)
	local em = assert(asset:CreateEditableMesh(), "Memória de malha indisponível")
	local o, normal = vista.o, em:AddNormal(V(0, 0, -1))
	local antes, menor, maior
	menor, maior = V(1, 1, 1) * 1e6, V(1, 1, 1) * -1e6
	for _, linha in vista.p do
		local par = {}
		for i = 2, 3 do
			local fx, fy = linha[i], linha[1]
			-- Visto de frente, a direita da imagem fica em -X.
			local pos = V((0.5 - fx) * m.l, m.b + (1 - fy) * m.a, 0)
			menor, maior = menor:Min(pos), maior:Max(pos)
			par[i - 1] = { em:AddVertex(pos), em:AddUV(Vector2.new(o[1] + fx * o[3], o[2] + fy * o[4])) }
		end
		if antes then
			for _, t in { { antes[1], par[1], par[2] }, { antes[1], par[2], antes[2] } } do
				local f = em:AddTriangle(t[1][1], t[2][1], t[3][1])
				em:SetFaceUVs(f, { t[1][2], t[2][2], t[3][2] })
				em:SetFaceNormals(f, { normal, normal, normal })
			end
		end
		antes = par
	end
	-- Quem usa posiciona a peça pelo centro da caixa. Desconte esse centro
	-- dos vértices para que a translação seja aplicada uma única vez.
	local centro = (menor + maior) / 2
	for _, id in em:GetVertices() do
		em:SetPosition(id, em:GetPosition(id) - centro)
	end
	local fixo = asset:CreateEditableMeshAsync(Content.fromObject(em), { FixedSize = true })
	em:Destroy()
	local parte = asset:CreateMeshPartAsync(Content.fromObject(fixo), { CollisionFidelity = Enum.CollisionFidelity.Box })
	parte.Anchored, parte.CanCollide, parte.CanQuery, parte.CanTouch, parte.CastShadow = true, false, false, false, false
	parte.DoubleSided, parte.Material = true, Enum.Material.Sand
	return { parte = parte, tam = parte.Size, centro = centro }
end
local function serie(dados, sa)
	local r = { vistas = {}, alto = dados.a, tronco = dados.t }
	for i, vista in dados.v do
		local x = malha(dados, vista)
		sa:Clone().Parent = x.parte
		r.vistas[i] = x
		task.wait()
	end
	return r
end
-- `pasta`: os textos de roblox/malhas. Monta K.arvores e K.rasteiras, por espécie.
function K.iniciar(pasta)
	local medidas = http:JSONDecode(pasta:WaitForChild("ImpMedidas", 20).Value)
	for _, q in { { "ImpArvores", medidas.arvores, 1024 }, { "ImpNovas", medidas.novas, 576 } } do
		local cor = Superficie.ler(pasta:WaitForChild(q[1], 20).Value, 1024, q[3])
		local temRelevo, relevo = pcall(function() return Superficie.ler(pasta:WaitForChild(q[1] .. "N", 20).Value, 512, q[3] // 2) end)
		local sa = Superficie.nova(cor, Color3.new(0.84, 0.86, 0.8), true, if temRelevo then relevo else nil)
		for nome, d in q[2] do K.arvores[nome:match("^[^_]+")] = serie(d, sa) end
	end
	local chao = Superficie.nova(Superficie.ler(pasta:WaitForChild("ImpRasteiras", 20).Value, 512, 512), Color3.new(0.84, 0.86, 0.8), true)
	for nome, d in medidas.rasteiras do K.rasteiras[nome:match("^[^_]+")] = serie(d, chao) end
	K.pronto = true
end
-- Rumo da câmera em volta da planta: índice da vista e giro do cartão, já virado para quem olha.
function K.vista(serie_, rot, dx, dz)
	local rumo = math.atan2(dx, dz)
	local n = #serie_.vistas
	return math.round((rumo - rot) / (2 * math.pi) * n) % n + 1, rumo + math.pi
end
return K
