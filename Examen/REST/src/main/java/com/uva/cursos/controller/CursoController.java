package com.uva.cursos.controller;

import com.uva.cursos.entity.Curso;
import com.uva.cursos.repository.CursoRepository;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/cursos")
@CrossOrigin(origins = "*")
public class CursoController {

    private final CursoRepository cursoRepository;

    public CursoController(CursoRepository cursoRepository) {
        this.cursoRepository = cursoRepository;
    }

 
    @GetMapping
    public List<Curso> getAll() {
        return cursoRepository.findAll();
    }


    @GetMapping("/{id}")
    public ResponseEntity<Curso> getById(@PathVariable Integer id) {
        return cursoRepository.findById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @PostMapping
    public ResponseEntity<Curso> create(@RequestBody Curso curso) {
        Curso nuevo = cursoRepository.save(curso);
        return ResponseEntity.ok(nuevo);
    }

    
    @PutMapping("/{id}")
    public ResponseEntity<Curso> update(@PathVariable Integer id, @RequestBody Curso datos) {
        return cursoRepository.findById(id)
                .map(curso -> {
                    curso.setClave(datos.getClave());
                    curso.setNombre(datos.getNombre());
                    curso.setCreditos(datos.getCreditos());
                    curso.setIdProfesor(datos.getIdProfesor());
                    Curso actualizado = cursoRepository.save(curso);
                    return ResponseEntity.ok(actualizado);
                })
                .orElse(ResponseEntity.notFound().build());
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> delete(@PathVariable Integer id) {
        return cursoRepository.findById(id)
                .map(curso -> {
                    cursoRepository.delete(curso);
                    return ResponseEntity.noContent().<Void>build();
                })
                .orElse(ResponseEntity.notFound().build());
    }

    @DeleteMapping("/por-nombre/{nombre}")
    public ResponseEntity<Void> deleteByNombre(@PathVariable String nombre) {
        return cursoRepository.findByNombre(nombre)
                .map(curso -> {
                    cursoRepository.delete(curso);
                    return ResponseEntity.noContent().<Void>build();
                })
                .orElse(ResponseEntity.notFound().build());
    }
}
