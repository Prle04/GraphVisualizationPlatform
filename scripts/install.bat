@echo off

echo Installing all dependencies...

pip install -r requirements.txt

echo All dependencies installed successfully!

echo Installing all components...

pip install ./api
pip install ./platform
pip install ./datasource-json
pip install ./datasource-wikipedia
pip install ./visualizer-simple
pip install ./visualizer-block

echo.
echo All components installed successfully!
pause