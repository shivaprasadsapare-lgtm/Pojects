using SolidWorks.Interop.sldworks;
using System;
using System.Runtime.InteropServices;
using System.Diagnostics;
using System.Threading;
using System.Reflection;

namespace SolidWorksWrapper
{
    /// <summary>
    /// Main wrapper class for SolidWorks API operations
    /// Provides type-safe access to SolidWorks COM objects
    /// </summary>
    public class SolidWorksAPI
    {
        private SldWorks _swApp;

        public SolidWorksAPI()
        {
            try
            {
                // Try to get/create SolidWorks instance
                _swApp = new SldWorks();

                if (_swApp == null)
                {
                    throw new Exception("Failed to get SolidWorks instance");
                }
                Console.WriteLine("Connected to SolidWorks instance");
            }
            catch (Exception ex) when (ex.Message.Contains("Class not registered") || ex.Message.Contains("80040154"))
            {
                // SolidWorks not running, start it
                Console.WriteLine("SolidWorks not running. Starting SolidWorks...");
                StartSolidWorks();

                // Retry creating the instance
                _swApp = new SldWorks();
                if (_swApp == null)
                {
                    throw new Exception("Failed to get SolidWorks instance after starting");
                }
                Console.WriteLine("Successfully started and connected to SolidWorks");
            }
            catch (Exception ex)
            {
                throw new Exception($"Error initializing SolidWorks: {ex.Message}");
            }
        }

        private void StartSolidWorks()
        {
            try
            {
                // Common SolidWorks installation paths
                string[] solidWorksPathCandidates = new[]
                {
                    @"C:\Program Files\SOLIDWORKS Corp_2025_SP5\SOLIDWORKS\SLDWORKS.exe",
                    @"C:\Program Files\SolidWorks Corp\SolidWorks\sldworks.exe",
                    @"C:\Program Files (x86)\SolidWorks Corp\SolidWorks\sldworks.exe",
                    @"C:\Program Files\SolidWorks\sldworks.exe",
                };

                string solidWorksPath = null;
                foreach (var path in solidWorksPathCandidates)
                {
                    if (System.IO.File.Exists(path))
                    {
                        solidWorksPath = path;
                        break;
                    }
                }

                if (solidWorksPath == null)
                {
                    throw new Exception("SolidWorks executable not found in common installation paths");
                }

                ProcessStartInfo psi = new ProcessStartInfo
                {
                    FileName = solidWorksPath,
                    UseShellExecute = true
                };

                Process.Start(psi);

                // Wait for SolidWorks to initialize (up to 30 seconds)
                for (int i = 0; i < 30; i++)
                {
                    try
                    {
                        var sw = new SldWorks();
                        if (sw != null)
                        {
                            Console.WriteLine("SolidWorks started successfully");
                            return;
                        }
                    }
                    catch
                    {
                        Thread.Sleep(1000);
                    }
                }

                throw new Exception("SolidWorks failed to start within 30 seconds");
            }
            catch (Exception ex)
            {
                throw new Exception($"Failed to start SolidWorks: {ex.Message}");
            }
        }

        /// <summary>
        /// Get the active SolidWorks document
        /// </summary>
        public IModelDoc2 GetActiveDocument()
        {
            try
            {
                var doc = _swApp.IActiveDoc2;
                if (doc == null)
                {
                    throw new Exception("No active SolidWorks document");
                }
                return doc;
            }
            catch (Exception ex)
            {
                throw new Exception($"Error getting active document: {ex.Message}");
            }
        }

        /// <summary>
        /// Check if SolidWorks is running
        /// </summary>
        public bool IsConnected => _swApp != null;

        public void Dispose()
        {
            // Cleanup if needed
            _swApp = null;
        }
    }
}
