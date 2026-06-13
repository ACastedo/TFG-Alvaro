<?php
if (!isset($_POST['accept-policy'])) {
    echo "<!DOCTYPE html><html lang='es'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>Petición Denegada</title></head>";
    echo "<body style='font-family: sans-serif; display: flex; justify-content: center; align-items: center; height: 100vh; background-color: #f4f4f9;'>";
    echo "<div style='background-color: #fff3cd; color: #856404; padding: 40px; text-align: center; border: 2px solid #ffeeba; border-radius: 10px; box-shadow: 0 4px 10px rgba(0,0,0,0.1); max-width: 500px;'>";
    echo "<h1 style='font-size: 24px; margin-bottom: 15px;'>⚠️ Petición Inválida</h1>";
    echo "<p>No se puede procesar la solicitud. Es obligatorio aceptar explícitamente las Políticas de Ciberseguridad de la pasarela.</p>";
    echo "<p style='margin-top: 20px;'><a href='index.html' style='color: #0056b3; font-weight: bold; text-decoration: none;'>Volver al portal cautivo</a></p>";
    echo "</div></body></html>";

    exit();
}

$ip_cliente = $_SERVER['REMOTE_ADDR'];

$directorio_autorizaciones = "/tmp/autorizaciones/";
$archivo_blacklist = "/tmp/blacklist.txt";

if (file_exists($archivo_blacklist)) {
    $contenido_blacklist = file_get_contents($archivo_blacklist);

    if (strpos($contenido_blacklist, $ip_cliente) !== false) {

        echo "<!DOCTYPE html><html lang='es'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>Acceso Bloqueado</title></head>";
        echo "<body style='font-family: sans-serif; display: flex; justify-content: center; align-items: center; height: 100vh; background-color: #222;'>";
        echo "<div style='background-color: #ffe6e6; color: #cc0000; padding: 40px; text-align: center; border: 2px solid #cc0000; border-radius: 10px; max-width: 500px; box-shadow: 0 4px 15px rgba(204,0,0,0.3);'>";
        echo "<h1 style='font-size: 24px; margin-bottom: 15px;'>ACCESO BLOQUEADO (IPS)</h1>";
        echo "<p>Su dispositivo (IP: <strong>$ip_cliente</strong>) ha sido neutralizado por el Sistema de Prevención de Intrusiones debido a una violación de las políticas de ciberseguridad.</p>";
        echo "<p style='margin-top: 15px; font-size: 14px; font-weight: bold;'>El incidente ha sido registrado en la telemetría del vehículo.</p>";
        echo "</div></body></html>";

        exit(); 
    }
}

if (!is_dir($directorio_autorizaciones)) {
    mkdir($directorio_autorizaciones, 0777, true);
}

$archivo_flag = $directorio_autorizaciones . $ip_cliente;

if (touch($archivo_flag)) {

    echo "<!DOCTYPE html><html lang='es'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>Acceso Concedido</title></head>";
    echo "<body style='font-family: sans-serif; display: flex; justify-content: center; align-items: center; height: 100vh; background-color: #f4f4f9;'>";
    echo "<div style='background-color: #e6f7ff; color: #0056b3; padding: 40px; text-align: center; border: 2px solid #0056b3; border-radius: 10px; max-width: 500px; box-shadow: 0 4px 10px rgba(0,0,0,0.1);'>";
    echo "<h1 style='font-size: 24px; margin-bottom: 15px;'>✅ ACCESO CONCEDIDO</h1>";
    echo "<p>El enrutamiento para la IP <strong>$ip_cliente</strong> se está procesando de forma segura.</p>";
    echo "<p style='margin-top: 15px; font-size: 14px;'>Ya dispones de conexión de tránsito a través del nodo móvil.</p>";
    echo "</div></body></html>";

} else {
    echo "Error interno del servidor al procesar la solicitud de red.";
}
?>