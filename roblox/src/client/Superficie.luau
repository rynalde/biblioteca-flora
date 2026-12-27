-- Acabamento das plantas: cor, recorte e rugosidade. Folha seca é fosca; só a chuva lhe dá brilho.
local asset, encoding = game:GetService("AssetService"), game:GetService("EncodingService")
local M = {}
local LADO = 8
local rug, atual

local function imagem()
	if rug then return rug end
	rug = assert(asset:CreateEditableImage({ Size = Vector2.new(LADO, LADO) }), "Memória de imagem indisponível")
	M.molhar(0)
	return rug
end
-- Texto base64/zstd de roblox/malhas para uma imagem RGBA.
function M.ler(texto, w, h)
	local rgba = encoding:DecompressBuffer(encoding:Base64Decode(buffer.fromstring(texto)), Enum.CompressionAlgorithm.Zstd)
	assert(buffer.len(rgba) == w * h * 4, "Tamanho de imagem inesperado")
	local img = assert(asset:CreateEditableImage({ Size = Vector2.new(w, h) }), "Memória de imagem indisponível")
	img:WritePixelsBuffer(Vector2.zero, img.Size, rgba)
	return Content.fromObject(img)
end
-- k de 0 (seco) a 1 (encharcado). Uma imagem de 8×8 serve a todas as plantas: regravá-la molha a mata inteira de uma vez.
function M.molhar(k)
	local v = math.round(255 - 118 * math.clamp(k, 0, 1))
	if not rug or v == atual then return end
	atual = v
	rug:WritePixelsBuffer(Vector2.zero, rug.Size, buffer.fromstring(string.rep(string.char(v, v, v, 255), LADO * LADO)))
end
-- `recorte`: usa o alfa da cor. Sem ele a planta fica no passe opaco, que é o barato.
function M.nova(cor, tom, recorte, relevo)
	local mapas = { ColorMap = cor, RoughnessMap = Content.fromObject(imagem()) }
	if relevo then mapas.NormalMap = relevo end
	local sa = asset:CreateSurfaceAppearanceAsync(mapas)
	sa.AlphaMode = if recorte then Enum.AlphaMode.Transparency else Enum.AlphaMode.Overlay
	sa.Color = tom or Color3.new(1, 1, 1)
	return sa
end
return M
